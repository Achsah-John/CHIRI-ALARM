import streamlit as st
import cv2
import datetime
import time
import pygame
import tempfile
import threading
import os
import random
from PIL import Image

# 🎵 Initialize pygame mixer
pygame.mixer.init()

# 🎭 Random messages
alarm_messages = [
    "🎉 Rise and shine, you magnificent creature!",
    "🚨 Time to face the chaos!",
    "🌞 The sun called — it misses your face.",
    "🧠 Your brain is rebooting... please smile to continue.",
    "😈 You can’t snooze me. I’m powered by joy."
]

smile_challenges = [
    "😬 Show me those pearly whites!",
    "😁 Give me your best toothpaste commercial grin!",
    "😎 Smile like you just got promoted!",
    "😜 Bonus points for a goofy face!"
]

# 🧠 Load Haar cascades
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
smile_cascade = cv2.CascadeClassifier('haarcascade_smile.xml')

# 🎨 Streamlit UI
st.set_page_config(page_title="Smile Alarm", page_icon="😴")
st.title("😄 Wake Up With a Smile!")
st.markdown("Because nothing says *'I'm ready for the day'* like grinning at your webcam at 7 AM.")

alarm_time = st.text_input("⏰ When should I annoy you? (HH:MM:SS)", value="07:00:00")
audio_file = st.file_uploader("🎵 Drop your favorite wake-up jam here", type=["mp3", "wav"])
start_button = st.button("🚀 Launch the Alarm")

status = st.sidebar.empty()
countdown_display = st.sidebar.empty()
progress = st.sidebar.progress(0)
smile_image = st.empty()

def detect_smile():
    cap = cv2.VideoCapture(0)
    smile_detected = False
    stframe = st.empty()

    status.info(random.choice(smile_challenges))

    while not smile_detected:
        ret, frame = cap.read()
        if not ret:
            status.error("Camera error.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            roi_color = frame[y:y+h, x:x+w]
            smiles = smile_cascade.detectMultiScale(roi_gray, scaleFactor=1.8, minNeighbors=20)

            for (sx, sy, sw, sh) in smiles:
                cv2.rectangle(roi_color, (sx, sy), (sx+sw, sy+sh), (0, 255, 0), 2)
                status.success("Smile detected! Alarm dismissed.")
                cv2.imwrite("smile_snap.jpg", frame)
                smile_image.image("smile_snap.jpg", caption="📸 You smiled! The alarm is pleased.")
                st.balloons()
                smile_detected = True
                break
            if smile_detected:
                break

        stframe.image(frame, channels="BGR")
        time.sleep(0.05)

    cap.release()
    cv2.destroyAllWindows()

def start_alarm(alarm_time, audio_path):
    try:
        now = datetime.datetime.now()
        target = datetime.datetime.strptime(alarm_time, "%H:%M:%S").replace(
            year=now.year, month=now.month, day=now.day
        )
        if now > target:
            target += datetime.timedelta(days=1)

        total_seconds = (target - now).total_seconds()
        status.info(f"Alarm set for {alarm_time}")

        while True:
            now = datetime.datetime.now()
            remaining = target - now
            countdown_display.markdown(f"⏳ Time until alarm: **{str(remaining).split('.')[0]}**")

            elapsed = total_seconds - remaining.total_seconds()
            progress.progress(min(1.0, elapsed / total_seconds))

            if remaining.total_seconds() <= 0:
                status.warning(random.choice(alarm_messages))
                pygame.mixer.music.load(audio_path)
                pygame.mixer.music.play(-1)
                detect_smile()
                pygame.mixer.music.stop()
                break
            time.sleep(1)
    except Exception as e:
        status.error(f"Alarm error: {e}")

if start_button and audio_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
        tmp.write(audio_file.read())
        tmp_path = tmp.name
    threading.Thread(target=start_alarm, args=(alarm_time, tmp_path)).start()
