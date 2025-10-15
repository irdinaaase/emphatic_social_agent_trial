import cv2
import mediapipe as mp
import pygame
import threading
import time

# ========== CAMERA FOCUS DETECTION ==========
focus_flag = False  # True = face detected, False = not detected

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

        focus_flag = bool(results.multi_face_landmarks)  # True if face detected

        # Display face detection on camera
        text = "Focused ✅" if focus_flag else "Not Focused ❌"
        color = (0, 255, 0) if focus_flag else (0, 0, 255)
        cv2.putText(frame, text, (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("Camera Focus", frame)

        if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
            break

    cap.release()
    cv2.destroyAllWindows()


# ========== ACTIVITY TRACKER (Pygame) ==========
def game_window():
    global focus_flag
    pygame.init()
    screen = pygame.display.set_mode((700, 400))
    pygame.display.set_caption("Educational Game - Focus Monitor")
    font = pygame.font.Font(None, 36)

    last_action_time = time.time()
    inactive_threshold = 5
    running = True

    while running:
        screen.fill((255, 255, 255))
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
                last_action_time = time.time()

        elapsed = time.time() - last_action_time
        active = elapsed <= inactive_threshold

        # Determine focus state
        if focus_flag and active:
            status = "🟢 Fully Focused"
            color = (0, 150, 0)
        elif focus_flag and not active:
            status = "🟡 Idle (Not Interacting)"
            color = (255, 200, 0)
        else:
            status = "🔴 Not Focused (Look at the Screen)"
            color = (255, 0, 0)

        text = font.render(status, True, color)
        screen.blit(text, (120, 180))

        pygame.display.flip()

    pygame.quit()


# ========== RUN BOTH IN PARALLEL ==========
# Run camera in separate thread
camera_thread = threading.Thread(target=camera_focus_tracker)
camera_thread.daemon = True
camera_thread.start()

# Run game window
game_window()
