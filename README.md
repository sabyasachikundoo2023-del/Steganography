# 🔐 CipherVision v2.1

Advanced Image & Video Steganography Suite using **LSB Bit-Manipulation** and **Lossless FFV1 Encoding**.

> ⚠️ **Technical Note** — This tool is designed for lossless media formats (PNG/MKV). Compression from social media platforms (WhatsApp, Discord) will destroy hidden data.

---

## 🔗 Project Highlights
- **Steganography Type:** Least Significant Bit (LSB)
- **Primary Architecture:** Intra-frame Bit Injection
- **Visual Aesthetic:** Minimalist Glassmorphism / Dark Cyberpunk

---

## ✨ Features
- **Pixel-Level Precision** — Direct LSB manipulation of RGB channels for undetectable data hiding.
- **Lossless Video Vault** — High-performance frame-by-frame injection using the FFV1 codec.
- **Real-time Capacity Gauge** — Dynamic "Bit-Estate" counter based on media dimensions ($Width \times Height \times Channels$).
- **Micro-interactions** — Integrated `streamlit-lottie` animations for encoding/decoding feedback.
- **Glassmorphism UI** — Custom-styled Streamlit interface with a professional dark theme.

---

## 📊 Technical Specifications
| Component | Standard |
| :--- | :--- |
| **Image Encoding** | LSB (Least Significant Bit) |
| **Video Codec** | FFV1 (Lossless Intra-frame) |
| **Supported Images** | PNG, BMP, TIFF |
| **Supported Videos** | MKV, AVI (Lossless containers) |

---

## 🚀 Installation & Usage

```bash
# Install requirements
pip install streamlit opencv-python-headless numpy pillow streamlit-lottie requests

# Launch the app
streamlit run app.py