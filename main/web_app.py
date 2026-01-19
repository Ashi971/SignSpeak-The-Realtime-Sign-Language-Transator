import streamlit as st
import cv2
import numpy as np
from final_pred import Application

st.set_page_config(layout="wide")
st.title("Sign Language to Text & Speech")

run = st.checkbox("Start Camera")

FRAME_WINDOW = st.image([])

if run:
    app = Application()
    cap = cv2.VideoCapture(0)

    while run:
        ret, frame = cap.read()
        if not ret:
            st.error("Camera not accessible")
            break

        # 🔁 SAME PROCESSING AS final_pred.py
        frame = app.process_frame(frame)

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        FRAME_WINDOW.image(frame)

    cap.release()
