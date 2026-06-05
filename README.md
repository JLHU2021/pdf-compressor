# 📄 PDF Compressor

A simple web-based PDF compression tool built with **Streamlit** and **Ghostscript**.

Compress PDF files locally in your browser — nothing is uploaded to the internet.

## Features

- 🖱️ Drag-and-drop file upload
- 🎚️ 4 compression levels (Low / Medium / High / Maximum)
- 📊 Before/after file size comparison
- ⬇️ One-click download
- 🔒 100% local processing

## Prerequisites

- Python 3.10+
- [Ghostscript](https://ghostscript.com/releases/gsdnld.html) (`gs`) installed and available in PATH

  ```bash
  # Ubuntu / Debian
  sudo apt install ghostscript

  # macOS
  brew install ghostscript
  ```

## Quick Start

```bash
git clone https://github.com/<your-username>/pdf-compressor.git
cd pdf-compressor
pip install -r requirements.txt
streamlit run app.py
```

Then open [http://localhost:8501](http://localhost:8501) in your browser.

## Compression Levels

| Level | Ghostscript Preset | Approx. DPI | Best For |
|---|---|---|---|
| Low | `/printer` | 300 | High-quality printing |
| **Medium** | `/ebook` | 150 | General use (recommended) |
| High | `/screen` | 72 | On-screen viewing |
| Maximum | `/screen` + aggressive downsampling | 36 | Smallest possible file |

## License

MIT
