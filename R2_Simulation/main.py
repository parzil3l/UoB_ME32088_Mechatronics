
import pygame
import sys

# ==========================================
# 1. INITIALISE PYGAME
# ==========================================

pygame.init()

# ==========================================
# 2. WINDOW SETTINGS
# ==========================================

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("R2 Security System Simulation")

clock = pygame.time.Clock()

# ==========================================
# 3. COLOURS
# ==========================================

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (180, 180, 180)
DARK_GREY = (70, 70, 70)
BLUE = (50, 120, 255)
RED = (230, 60, 60)
GREEN = (50, 180, 90)

# ==========================================
# 4. ARENA SETTINGS
# ==========================================

ARENA_MARGIN = 50

ARENA_WIDTH = WINDOW_WIDTH - 2 * ARENA_MARGIN
ARENA_HEIGHT = WINDOW_HEIGHT - 2 * ARENA_MARGIN

arena = pygame.Rect(
    ARENA_MARGIN,
    ARENA_MARGIN,
    ARENA_WIDTH,
    ARENA_HEIGHT
)

# ==========================================
# 5. ROBOT SETTINGS
# ==========================================

# R1: Target robot

R1_RADIUS = 18

R1_POSITION = [250, 350]


# R2: Security turret

R2_RADIUS = 25

R2_POSITION = [700, 350]

# ==========================================
# 6. FONTS
# ==========================================

font = pygame.font.SysFont("Arial", 22)
small_font = pygame.font.SysFont("Arial", 16)

# ==========================================
# 7. DRAWING FUNCTIONS
# ==========================================

def draw_arena():

    # Background
    screen.fill(DARK_GREY)

    # Arena boundary
    pygame.draw.rect(screen, WHITE, arena, 3)

    # Arena label
    label = font.render("SIMULATION ARENA", True, WHITE)

    screen.blit(label, (ARENA_MARGIN, 15))


def draw_r1():

    # Draw R1 as a blue circle
    pygame.draw.circle(
        screen,
        BLUE,
        R1_POSITION,
        R1_RADIUS
    )

    # Label
    label = small_font.render("R1", True, WHITE)

    screen.blit(
        label,
        (R1_POSITION[0] - 12, R1_POSITION[1] + 25)
    )


def draw_r2():

    # Draw R2 as a red circle
    pygame.draw.circle(
        screen,
        RED,
        R2_POSITION,
        R2_RADIUS
    )

    # Label
    label = small_font.render("R2", True, WHITE)

    screen.blit(
        label,
        (R2_POSITION[0] - 12, R2_POSITION[1] + 30)
    )


# ==========================================
# 8. MAIN SIMULATION LOOP
# ==========================================

running = True

while running:

    # Check for user input
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # Draw everything
    draw_arena()
    draw_r1()
    draw_r2()

    # Update display
    pygame.display.flip()

    # Limit simulation to 60 frames per second
    clock.tick(60)


# ==========================================
# 9. CLOSE PYGAME
# ==========================================

pygame.quit()
sys.exit()
