"""
PDF Compressor — A simple web-based PDF compression tool.
Uses Ghostscript (gs) as the compression backend, exposed through a Streamlit UI.
"""

import subprocess
import tempfile
import os
from pathlib import Path

import streamlit as st

# Ghostscript preset mapping: higher compression → lower DPI / more aggressive settings
COMPRESSION_PRESETS = {
    "Low (best quality)": {
        "setting": "/printer",
        "extra_args": [],
        "description": "~300 dpi, suitable for high-quality printing",
    },
    "Medium (recommended)": {
        "setting": "/ebook",
        "extra_args": [],
        "description": "~150 dpi, good balance of size and quality",
    },
    "High (small file)": {
        "setting": "/screen",
        "extra_args": [],
        "description": "~72 dpi, suitable for on-screen viewing",
    },
    "Maximum (smallest)": {
        "setting": "/screen",
        "extra_args": [
            "-dColorImageResolution=36",
            "-dGrayImageResolution=36",
            "-dMonoImageResolution=72",
            "-dColorImageDownsampleType=/Bicubic",
            "-dGrayImageDownsampleType=/Bicubic",
            "-dDownsampleColorImages=true",
            "-dDownsampleGrayImages=true",
        ],
        "description": "Aggressive downsampling, smallest possible file",
    },
}


def format_size(size_bytes: int) -> str:
    """Return a human-readable file size string."""
    for unit in ("B", "KB", "MB", "GB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def compress_pdf(input_bytes: bytes, preset: dict) -> bytes | None:
    """
    Compress a PDF using Ghostscript with the given preset.
    Returns the compressed PDF bytes, or None on failure.
    """
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as src:
        src.write(input_bytes)
        src_path = src.name

    out_path = src_path + ".out.pdf"

    try:
        gs_cmd = [
            "gs",
            "-sDEVICE=pdfwrite",
            "-dCompatibilityLevel=1.4",
            f"-dPDFSETTINGS={preset['setting']}",
            "-dNOPAUSE",
            "-dBATCH",
            "-dQUIET",
            "-dEmbedAllFonts=true",
            "-dSubsetFonts=true",
            "-dColorImageDownsampleType=/Bicubic",
            "-dGrayImageDownsampleType=/Bicubic",
            *preset["extra_args"],
            f"-sOutputFile={out_path}",
            src_path,
        ]

        result = subprocess.run(
            gs_cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode != 0:
            st.error(f"Ghostscript error:\n{result.stderr}")
            return None

        with open(out_path, "rb") as f:
            return f.read()

    except FileNotFoundError:
        st.error(
            "Ghostscript (`gs`) is not installed or not found in PATH.\n\n"
            "Install it with:\n"
            "- **Ubuntu/Debian:** `sudo apt install ghostscript`\n"
            "- **macOS:** `brew install ghostscript`\n"
            "- **Windows:** download from https://ghostscript.com/releases/gsdnld.html"
        )
        return None
    except subprocess.TimeoutExpired:
        st.error("Compression timed out. The file may be too large.")
        return None
    finally:
        for path in (src_path, out_path):
            try:
                os.unlink(path)
            except OSError:
                pass


# ── Streamlit UI ────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="PDF Compressor",
    page_icon="📄",
    layout="centered",
)

st.title("📄 PDF Compressor")
st.caption("Compress PDF files locally using Ghostscript. Nothing is uploaded to the internet.")

# ── Sidebar: compression settings ──────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Compression Settings")
    level = st.radio(
        "Compression level",
        options=list(COMPRESSION_PRESETS.keys()),
        index=1,
        help="Higher compression reduces file size but may lower image quality.",
    )
    st.info(COMPRESSION_PRESETS[level]["description"])

# ── Main area ──────────────────────────────────────────────────────────────
uploaded_file = st.file_uploader(
    "Upload a PDF file",
    type=["pdf"],
    help="Your file is processed locally and never leaves your machine.",
)

if uploaded_file is not None:
    input_bytes = uploaded_file.read()
    input_size = len(input_bytes)

    st.markdown(
        f"""
        **File:** `{uploaded_file.name}`
        **Original size:** {format_size(input_size)}
        """
    )

    if st.button("🗜️ Compress PDF", type="primary", use_container_width=True):
        with st.spinner("Compressing… this may take a moment for large files."):
            output_bytes = compress_pdf(input_bytes, COMPRESSION_PRESETS[level])

        if output_bytes is not None:
            output_size = len(output_bytes)
            ratio = (1 - output_size / input_size) * 100 if input_size > 0 else 0

            # Show results in columns
            col1, col2, col3 = st.columns(3)
            col1.metric("Original", format_size(input_size))
            col2.metric("Compressed", format_size(output_size), delta=f"{-ratio:.1f}%")
            col3.metric("Saved", format_size(input_size - output_size))

            if output_size >= input_size:
                st.warning(
                    "The compressed file is not smaller. This can happen with already-optimized PDFs. "
                    "Try a higher compression level."
                )

            # Prepare download filename
            stem = Path(uploaded_file.name).stem
            download_name = f"{stem}_compressed.pdf"

            st.download_button(
                label="⬇️ Download Compressed PDF",
                data=output_bytes,
                file_name=download_name,
                mime="application/pdf",
                use_container_width=True,
            )

else:
    st.info("👆 Upload a PDF file to get started.")
