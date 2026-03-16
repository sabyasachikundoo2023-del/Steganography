import streamlit as st
import cv2
import numpy as np
from PIL import Image
import os
import tempfile
import time
import requests
from streamlit_lottie import st_lottie

# --- 1. UI CONFIGURATION & THEME ---
st.set_page_config(
    page_title="CipherVision | Steganography Suite",
    page_icon="🔐",
    layout="wide"
)

def apply_custom_css():
    st.markdown("""
    <style>
    /* Dark Cyberpunk / Glassmorphism Theme */
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        color: #e0e0e0;
    }
    
    /* Sleek Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(15, 12, 41, 0.8);
        border-right: 1px solid rgba(0, 212, 255, 0.2);
    }

    /* Glass Cards for Uploaders */
    .stFileUploader {
        background: rgba(255, 255, 255, 0.03);
        border: 1px dashed rgba(0, 212, 255, 0.3);
        border-radius: 15px;
        padding: 20px;
    }

    /* Custom Button Styling */
    .stButton > button {
        width: 100%;
        background-color: #00d4ff;
        color: #0f0c29;
        font-weight: bold;
        border: none;
        transition: 0.3s;
    }
    .stButton > button:hover {
        background-color: #008fb3;
        box-shadow: 0px 0px 15px #00d4ff;
    }

    /* Status Container */
    div[data-testid="stStatusContainer"] {
        background: rgba(0, 212, 255, 0.1);
        border: 1px solid #00d4ff;
    }
    </style>
    """, unsafe_allow_html=True)

def load_lottie(url):
    try:
        r = requests.get(url, timeout=5)
        return r.json() if r.status_code == 200 else None
    except:
        return None

# --- 2. STEGANOGRAPHY CORE LOGIC ---

def msg_to_bin(msg):
    if isinstance(msg, str):
        return ''.join([format(ord(i), "08b") for i in msg])
    elif isinstance(msg, (bytes, np.ndarray)):
        return [format(i, "08b") for i in msg]
    elif isinstance(msg, (int, np.uint8)):
        return format(msg, "08b")

def encode_lsb(image, secret_msg):
    img = np.array(image).copy()
    secret_msg += "#####"  # Terminal Delimiter
    binary_msg = msg_to_bin(secret_msg)
    data_len = len(binary_msg)
    
    idx = 0
    flat_img = img.reshape(-1)
    
    for i in range(len(flat_img)):
        if idx < data_len:
            # Use 254 (11111110) to clear the LSB safely
            cleared_pixel = flat_img[i] & np.uint8(254)
            bit_to_add = np.uint8(binary_msg[idx])
            flat_img[i] = cleared_pixel | bit_to_add
            idx += 1
        else:
            break
    return Image.fromarray(flat_img.reshape(img.shape))

    
def decode_lsb(image):
    img = np.array(image)
    binary_data = ""
    flat_img = img.reshape(-1)
    
    # We extract bits in chunks of 8 to check for delimiter early
    decoded_msg = ""
    current_byte = ""
    
    for i in range(len(flat_img)):
        current_byte += str(flat_img[i] & 1)
        if len(current_byte) == 8:
            char = chr(int(current_byte, 2))
            decoded_msg += char
            current_byte = ""
            if decoded_msg.endswith("#####"):
                return decoded_msg[:-5]
    return "No hidden message detected or file is corrupted."

# --- 3. MAIN APP INTERFACE ---

apply_custom_css()
lottie_scan = load_lottie("https://assets10.lottiefiles.com/packages/lf20_m6cu96p9.json")

# Sidebar Branding
with st.sidebar:
    st.title("🔐 CIPHER-V")
    st.markdown("---")
    st.write("Senior Engineering Suite v2.1")
    st.caption("Lossless LSB Encoding Engine")

tab1, tab2 = st.tabs(["🖼️ Image Steganography", "🎬 Video Steganography"])

# --- IMAGE TAB ---
with tab1:
    st.header("Image Layer Injection")
    up_col, res_col = st.columns([1, 1])
    
    with up_col:
        img_file = st.file_uploader("Upload Cover Image (PNG recommended)", type=['png', 'bmp'])
        if img_file:
            img = Image.open(img_file).convert("RGB")
            st.image(img, caption="Original Media", use_container_width=True)
            
            # Dynamic Capacity Calculation
            max_chars = (img.size[0] * img.size[1] * 3) // 8
            st.info(f"📁 Available Space: **{max_chars - 5}** characters")

    with res_col:
        if img_file:
            task = st.radio("Select Operation", ["Hide Data", "Extract Data"])
            
            if task == "Hide Data":
                secret_text = st.text_area("Enter message to hide:", placeholder="Type your secret here...")
                if st.button("Start Encoding Process"):
                    if len(secret_text) > (max_chars - 5):
                        st.error("Error: Message exceeds image capacity.")
                    else:
                        with st.status("Initializing Bit-Stream...", expanded=True) as status:
                            if lottie_scan: st_lottie(lottie_scan, height=100, key="enc")
                            st.write("Performing Pixel-Level Manipulation...")
                            result_img = encode_lsb(img, secret_text)
                            time.sleep(1)
                            status.update(label="Encoding Complete!", state="complete")
                        
                        # Save to temp for download
                        tmp_img_path = "encoded_output.png"
                        result_img.save(tmp_img_path)
                        with open(tmp_img_path, "rb") as f:
                            st.download_button("💾 Download Result", f, file_name="secret_image.png")
            
            else:
                if st.button("Deep Scan Image"):
                    with st.status("Analyzing Least Significant Bits...", expanded=True) as status:
                        if lottie_scan: st_lottie(lottie_scan, height=100, key="dec")
                        hidden_msg = decode_lsb(img)
                        time.sleep(1)
                        status.update(label="Scan Finished", state="complete")
                    st.success("Message Found:")
                    st.code(hidden_msg)

# --- VIDEO TAB ---
with tab2:
    st.header("Video Frame Injection")
    st.warning("Video steganography requires FFV1 (Lossless) codec for retrieval.")
    
    vid_file = st.file_uploader("Upload Video File", type=['mp4', 'mkv', 'avi'])
    
    if vid_file:
        # Save uploaded video to a temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
            tmp.write(vid_file.read())
            tmp_path = tmp.name

        cap = cv2.VideoCapture(tmp_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        st.write(f"🎞️ Specs: {w}x{h} @ {fps} FPS")
        
        v_task = st.radio("Video Operation", ["Inject into Video", "Extract from Video"])
        
        if v_task == "Inject into Video":
            v_msg = st.text_area("Secret Message (Video)")
            if st.button("Process & Rebuild Video"):
                with st.status("Encoding Frames...", expanded=True) as status:
                    out_path = "output_lossless.mkv"
                    # FFV1 is the key for lossless video steganography
                    fourcc = cv2.VideoWriter_fourcc(*'FFV1')
                    out = cv2.VideoWriter(out_path, fourcc, fps, (w, h))
                    
                    ret, frame = cap.read()
                    if ret:
                        st.write("Injecting data into Frame 0...")
                        # Convert BGR to RGB for PIL
                        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        pil_frame = Image.fromarray(rgb_frame)
                        enc_frame = encode_lsb(pil_frame, v_msg)
                        # Back to BGR for OpenCV
                        new_frame = cv2.cvtColor(np.array(enc_frame), cv2.COLOR_RGB2BGR)
                        out.write(new_frame)
                    
                    st.write("Finalizing remaining frames (lossless copy)...")
                    while True:
                        ret, frame = cap.read()
                        if not ret: break
                        out.write(frame)
                    
                    out.release()
                    cap.release()
                    status.update(label="Video Successfully Encoded", state="complete")
                
                with open(out_path, "rb") as f:
                    st.download_button("💾 Download MKV", f, file_name="secret_video.mkv")
        
        else:
            if st.button("Scan First Frame"):
                ret, frame = cap.read()
                if ret:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    res = decode_lsb(Image.fromarray(rgb_frame))
                    st.success(f"Decoded: {res}")
                cap.release()

# Cleanup
if 'tmp_path' in locals():
    if os.path.exists(tmp_path):
        os.remove(tmp_path)