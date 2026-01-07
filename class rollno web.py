import streamlit as st
import pandas as pd
import cv2
from pyzbar.pyzbar import decode
import time

# --- Page Configuration ---
st.set_page_config(page_title="Student ID Scanner", page_icon="🎓", layout="wide")

# Custom Styling
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stHeader { color: #1E3A8A; }
    .dev-footer {
        position: fixed;
        bottom: 0;
        left: 0;
        width: 100%;
        background-color: #1E3A8A;
        color: white;
        text-align: center;
        padding: 10px;
        font-weight: bold;
    }
    .student-card {
        background-color: white;
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        border-left: 10px solid #1E3A8A;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Sidebar & Developer Credits ---
with st.sidebar:
    st.title("System Info")
    st.markdown("---")
    st.write("**Developer:**")
    st.success("✨ ABDULLAH MAQSOOD")
    st.info("Role: Lead Developer / Data Scientist")
    st.markdown("---")
    st.write("v1.0.0 - F2025 Release")

# --- Data Loading ---
@st.cache_data
def load_data():
    try:
        # header=1 matches your specific CSV structure
        data = pd.read_csv("roll no  sheet.csv", header=1)
        # Clean column names and Roll # data
        data.columns = [str(c).strip() for c in data.columns]
        data['Roll #'] = data['Roll #'].astype(str).str.strip()
        return data
    except Exception as e:
        st.error(f"Could not load CSV: {e}")
        return None

df = load_data()

# --- App UI ---
st.title("🎓 Student Information Retrieval System")
st.write("Point the student QR/Barcode toward the camera for instant data retrieval.")

col_left, col_right = st.columns([1, 1.2])

with col_left:
    st.subheader("📷 Live Scanner")
    scan_btn = st.button("🚀 Start Scanning", use_container_width=True)
    stop_btn = st.button("🛑 Stop Camera", use_container_width=True)
    
    # Placeholder for camera feed
    FRAME_WINDOW = st.image([])

# Session State to hold scan result
if 'scanned_id' not in st.session_state:
    st.session_state['scanned_id'] = None

# --- Scanner Logic ---
if scan_btn:
    cam = cv2.VideoCapture(0)
    # OPTIMIZATION: Low res makes camera open much faster
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 400)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 300)
    
    while True:
        success, frame = cam.read()
        if not success or stop_btn:
            break

        # Decode Barcode
        for barcode in decode(frame):
            st.session_state['scanned_id'] = barcode.data.decode("utf-8").strip()
            # Draw green rectangle on detection
            (x, y, w, h) = barcode.rect
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 6)
            break
        
        # Display the feed
        FRAME_WINDOW.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        if st.session_state['scanned_id']:
            time.sleep(0.5)
            break
            
    cam.release()
    st.rerun()

# --- Result Display ---
with col_right:
    st.subheader("📄 Student Profile")
    
    if st.session_state['scanned_id']:
        search_id = st.session_state['scanned_id']
        result = df[df["Roll #"] == search_id]

        if not result.empty:
            st.balloons()
            st.success(f"Record Found for: {search_id}")
            
            student = result.iloc[0]
            
            # Show COMPLETE info dynamically
            with st.container():
                st.markdown('<div class="student-card">', unsafe_allow_html=True)
                for column in df.columns:
                    val = student[column]
                    if pd.isna(val): val = "N/A"
                    st.markdown(f"**{column}:** {val}")
                st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.error(f"No student found with ID: {search_id}")
            st.warning("Hint: Check if the ID includes the 'M' suffix.")
    else:
        st.info("System Ready. Please initiate scan.")

# --- Fixed Footer ---
st.markdown(f'<div class="dev-footer">Developed by ABDULLAH MAQSOOD</div>', unsafe_allow_html=True)