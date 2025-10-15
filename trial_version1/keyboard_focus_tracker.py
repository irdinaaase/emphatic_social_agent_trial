import pygame
import time

# Initialize Pygame
pygame.init()

# Create window
screen = pygame.display.set_mode((600, 400))
pygame.display.set_caption("Focus Tracker - Mouse & Keyboard Activity")

# Font setup
font = pygame.font.Font(None, 36)

# Track time of last action
last_action_time = time.time()
inactive_threshold = 5  # seconds

running = True
while running:
    # Fill background color
    screen.fill((240, 240, 240))

    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        # Detect key or mouse activity
        elif event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION):
            last_action_time = time.time()

    # Calculate inactivity
    elapsed = time.time() - last_action_time
    if elapsed > inactive_threshold:
        status = "⚠️ Inactive for 5s"
        color = (255, 0, 0)
    else:
        status = "✅ Active"
        color = (0, 150, 0)

    # Display status on screen
    text = font.render(status, True, color)
    screen.blit(text, (180, 180))

    # Refresh the window
    pygame.display.flip()

pygame.quit()