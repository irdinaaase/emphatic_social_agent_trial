import cv2
import mediapipe as mp
import pygame
import threading
import time
from pynput import mouse, keyboard
import pandas as pd
from datetime import datetime

# --- FACE DETECTION SETUP ---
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
        if results.multi_face_landmarks:
            focus_status = "Focused ✅"
        else:
            focus_status = "Not Focused ❌"
        time.sleep(1)

# --- ACTIVITY TRACKER SETUP ---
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

# --- CSV SETUP ---
log_data = []

def log_to_csv(question, is_correct, score):
    global log_data
    log_data.append({
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "focus_status": focus_status,
        "activity_status": active_status,
        "question": question,
        "correct_answer": "Yes" if is_correct else "No",
        "score": score
    })
    # Save continuously
    df = pd.DataFrame(log_data)
    df.to_csv("focus_log.csv", index=False)

# --- GAME SETUP ---
pygame.init()
screen = pygame.display.set_mode((700, 500))
pygame.display.set_caption("Focus Learning Game")
font = pygame.font.Font(None, 36)

questions = [
    {"q": "What is 5 + 3?", "a": ["6", "7", "8", "9"], "c": 2},
    {"q": "What is the capital of France?", "a": ["London", "Paris", "Berlin", "Rome"], "c": 1},
    {"q": "Which planet is closest to the Sun?", "a": ["Venus", "Earth", "Mercury", "Mars"], "c": 2},
]
q_index = 0
score = 0

def draw_text(text, x, y, color=(255, 255, 255)):
    label = font.render(text, True, color)
    screen.blit(label, (x, y))

# --- RUN TRACKERS IN BACKGROUND THREADS ---
threading.Thread(target=camera_focus_tracker, daemon=True).start()
threading.Thread(target=activity_monitor, daemon=True).start()
mouse.Listener(on_move=on_mouse_move).start()
keyboard.Listener(on_press=on_key_press).start()

# --- MAIN GAME LOOP ---
running = True
while running:
    screen.fill((30, 30, 60))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            for i, ans in enumerate(questions[q_index]["a"]):
                if 200 < x < 500 and 200 + i*60 < y < 250 + i*60:
                    is_correct = (i == questions[q_index]["c"])
                    if is_correct:
                        score += 1
                    # Log data for this question
                    log_to_csv(questions[q_index]["q"], is_correct, score)
                    q_index += 1
                    if q_index >= len(questions):
                        running = False
                    break

    if q_index < len(questions):
        q = questions[q_index]
        draw_text(q["q"], 100, 100)
        for i, ans in enumerate(q["a"]):
            draw_text(f"{i+1}. {ans}", 200, 200 + i*60)

    draw_text(f"Focus: {focus_status}", 20, 400, (0, 255, 0) if '✅' in focus_status else (255, 0, 0))
    draw_text(f"Activity: {active_status}", 20, 440, (0, 255, 0) if '✅' in active_status else (255, 0, 0))
    draw_text(f"Score: {score}", 600, 20)

    pygame.display.flip()
    time.sleep(0.05)

pygame.quit()
cap.release()

# Final save after game ends
pd.DataFrame(log_data).to_csv("focus_log.csv", index=False)
print("✅ Data saved to focus_log.csv")
