import pygame
import pyttsx3
import random
import cv2
import mediapipe as mp
import threading
import time
from pynput import mouse, keyboard
import pandas as pd
from datetime import datetime

# ==========================
# 1️⃣ CAMERA FOCUS TRACKER
# ==========================
mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(refine_landmarks=True)
cap = cv2.VideoCapture(0)
focus_status = "Focused ✅"

def camera_focus_tracker():
    global focus_status
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)
        focus_status = "Focused ✅" if results.multi_face_landmarks else "Not Focused ❌"
        time.sleep(1)

# ==========================
# 2️⃣ ACTIVITY TRACKER
# ==========================
last_activity = time.time()
active_status = "Active ✅"

def on_mouse_move(x, y):
    global last_activity
    last_activity = time.time()

def on_key_press(key):
    global last_activity
    last_activity = time.time()

def activity_monitor():
    global active_status
    while True:
        if time.time() - last_activity > 5:
            active_status = "Inactive ❌"
        else:
            active_status = "Active ✅"
        time.sleep(1)

# ==========================
# 3️⃣ CSV DATA LOGGER
# ==========================
log_data = []

def log_to_csv(word, correct, score):
    global log_data
    log_data.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "focus_status": focus_status,
        "activity_status": active_status,
        "heard_word": word,
        "correct_answer": "Yes" if correct else "No",
        "score": score
    })
    pd.DataFrame(log_data).to_csv("focus_log.csv", index=False)

# ==========================
# 4️⃣ GAME SETUP (Pygame + Voice)
# ==========================
pygame.init()
screen = pygame.display.set_mode((800, 500))
pygame.display.set_caption("🎧 Hear & Match (Focus Game for Dyslexic Students)")
font = pygame.font.Font(None, 48)

engine = pyttsx3.init()
engine.setProperty('rate', 140)  # Slower speech for dyslexic learners

words = ["apple", "banana", "cat", "dog", "elephant", "fish", "grape", "hat"]
score = 0
correct_word = random.choice(words)

# --- Function to speak asynchronously ---
def say_in_thread(text):
    threading.Thread(target=lambda: speak_now(text), daemon=True).start()

def speak_now(text):
    engine.say(text)
    engine.runAndWait()

def draw_text(text, x, y, color=(255, 255, 255)):
    label = font.render(text, True, color)
    screen.blit(label, (x, y))

# ==========================
# 5️⃣ BACKGROUND THREADS
# ==========================
threading.Thread(target=camera_focus_tracker, daemon=True).start()
threading.Thread(target=activity_monitor, daemon=True).start()
mouse.Listener(on_move=on_mouse_move).start()
keyboard.Listener(on_press=on_key_press).start()

# ==========================
# 6️⃣ MAIN GAME LOOP
# ==========================
running = True
say_in_thread(f"Find the word that sounds like {correct_word}")

while running:
    screen.fill((40, 40, 70))
    draw_text("🎧 Listen and click the correct word:", 80, 60, (255, 230, 200))

    for i, word in enumerate(words):
        draw_text(word, 300, 150 + i * 40, (200, 255, 255))

    # Display focus & activity
    draw_text(f"Focus: {focus_status}", 20, 420, (0, 255, 0) if "✅" in focus_status else (255, 100, 100))
    draw_text(f"Activity: {active_status}", 20, 460, (0, 255, 0) if "✅" in active_status else (255, 100, 100))
    draw_text(f"Score: {score}", 650, 20, (255, 255, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            for i, word in enumerate(words):
                if 300 < x < 500 and 150 + i * 40 < y < 190 + i * 40:
                    correct = (word == correct_word)
                    if correct:
                        score += 1
                        say_in_thread("Good job!")
                    else:
                        say_in_thread("Try again!")

                    log_to_csv(correct_word, correct, score)
                    correct_word = random.choice(words)
                    say_in_thread(f"Find the word that sounds like {correct_word}")
                    break

    pygame.display.flip()
    time.sleep(0.05)

pygame.quit()
cap.release()
pd.DataFrame(log_data).to_csv("focus_log.csv", index=False)
print("✅ Data saved to focus_log.csv")
