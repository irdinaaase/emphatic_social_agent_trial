import cv2
import mediapipe as mp
import pygame
import threading
import time
import csv

# =========================
# CAMERA-BASED FOCUS TRACKER
# =========================
focus_flag = False  # True if face detected

def camera_focus_tracker():
    global focus_flag
    mp_face = mp.solutions.face_mesh
    face_mesh = mp_face.FaceMesh(refine_landmarks=True)
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)
        focus_flag = bool(results.multi_face_landmarks)

        # Show face focus on camera window
        text = "Focused ✅" if focus_flag else "Not Focused ❌"
        color = (0, 255, 0) if focus_flag else (0, 0, 255)
        cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("Camera Focus", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

# =========================
# QUIZ GAME WITH ACTIVITY
# =========================
def quiz_game():
    global focus_flag

    pygame.init()
    screen = pygame.display.set_mode((800, 500))
    pygame.display.set_caption("FocusQuiz: Stay Alert and Learn!")
    font = pygame.font.Font(None, 36)
    small_font = pygame.font.Font(None, 28)

    # Quiz data
    questions = [
        {"q": "What is 5 + 3?", "a": "8"},
        {"q": "What is the capital of France?", "a": "Paris"},
        {"q": "What is 9 - 4?", "a": "5"},
    ]
    current_q = 0
    user_answer = ""
    feedback = ""
    score = 0

    # Focus tracking
    last_action_time = time.time()
    inactive_threshold = 5

    # CSV logging setup
    with open("focus_log.csv", "w", newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Question", "Answer", "UserAnswer", "FocusStatus", "ReactionTime"])

    running = True
    question_start_time = time.time()

    while running:
        screen.fill((255, 255, 255))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                last_action_time = time.time()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        # Submit answer
                        correct = questions[current_q]["a"].lower()
                        status = "Focused" if focus_flag else "Distracted"
                        reaction_time = round(time.time() - question_start_time, 2)

                        if user_answer.lower() == correct:
                            feedback = "✅ Correct!"
                            score += 1
                        else:
                            feedback = f"❌ Wrong! Answer: {correct}"

                        # Log focus data
                        with open("focus_log.csv", "a", newline='') as f:
                            writer = csv.writer(f)
                            writer.writerow([
                                questions[current_q]["q"], correct, user_answer, status, reaction_time
                            ])

                        user_answer = ""
                        current_q += 1
                        if current_q >= len(questions):
                            feedback = f"Game Over! Final Score: {score}/{len(questions)}"
                            running = False
                        else:
                            question_start_time = time.time()

                    elif event.key == pygame.K_BACKSPACE:
                        user_answer = user_answer[:-1]
                    else:
                        user_answer += event.unicode

        # Activity & focus state
        elapsed = time.time() - last_action_time
        active = elapsed <= inactive_threshold

        if focus_flag and active:
            focus_status = "🟢 Fully Focused"
            color = (0, 150, 0)
        elif focus_flag and not active:
            focus_status = "🟡 Idle (No Activity)"
            color = (255, 200, 0)
        else:
            focus_status = "🔴 Not Focused (Look at the Screen!)"
            color = (255, 0, 0)

        # Display quiz question
        if current_q < len(questions):
            q_text = font.render(questions[current_q]["q"], True, (0, 0, 0))
            screen.blit(q_text, (100, 100))

            # User answer input
            ans_text = font.render(user_answer, True, (50, 50, 200))
            screen.blit(ans_text, (100, 180))

            instr = small_font.render("Type your answer and press ENTER", True, (100, 100, 100))
            screen.blit(instr, (100, 220))
        else:
            end_text = font.render(feedback, True, (0, 0, 0))
            screen.blit(end_text, (100, 200))

        # Feedback + Focus
        f_text = small_font.render(feedback, True, (0, 0, 0))
        screen.blit(f_text, (100, 260))

        focus_display = font.render(focus_status, True, color)
        screen.blit(focus_display, (100, 320))

        pygame.display.flip()

    pygame.quit()

# =========================
# RUN BOTH TOGETHER
# =========================
camera_thread = threading.Thread(target=camera_focus_tracker)
camera_thread.daemon = True
camera_thread.start()

quiz_game()
