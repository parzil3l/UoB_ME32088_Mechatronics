
import pygame
import sys
import math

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
# 6. R1 MOVEMENT SETTINGS
# ==========================================

# Determines whether R1 is currently being dragged

r1_dragging = False


# ==========================================
# 7. R2 ROTATION SETTINGS
# ==========================================

r2_angle = 0

ROTATION_SPEED = 45

FOV_ANGLE = 60

DETECTION_RANGE = 250


# ==========================================
# 8. FONTS
# ==========================================

font = pygame.font.SysFont("Arial", 22)
small_font = pygame.font.SysFont("Arial", 16)


# ==========================================
# 9. DRAWING FUNCTIONS
# ==========================================

def draw_arena():

    screen.fill(DARK_GREY)

    pygame.draw.rect(screen, WHITE, arena, 3)

    label = font.render("SIMULATION ARENA", True, WHITE)

    screen.blit(label, (ARENA_MARGIN, 15))


def draw_r1():

    pygame.draw.circle(
        screen,
        BLUE,
        R1_POSITION,
        R1_RADIUS
    )

    label = small_font.render("R1", True, WHITE)

    screen.blit(
        label,
        (R1_POSITION[0] - 12, R1_POSITION[1] + 25)
    )


def draw_r2():

    pygame.draw.circle(
        screen,
        RED,
        R2_POSITION,
        R2_RADIUS
    )

    angle_radians = math.radians(r2_angle)

    direction_length = 35

    end_x = R2_POSITION[0] + direction_length * math.cos(angle_radians)
    end_y = R2_POSITION[1] + direction_length * math.sin(angle_radians)

    pygame.draw.line(
        screen,
        WHITE,
        R2_POSITION,
        (round(end_x), round(end_y)),
        4
    )

    label = small_font.render("R2", True, WHITE)

    screen.blit(
        label,
        (R2_POSITION[0] - 12, R2_POSITION[1] + 30)
    )


# ==========================================
# 10. FIELD OF VISION FUNCTION
# ==========================================

def draw_field_of_vision():

    half_angle = FOV_ANGLE / 2

    left_angle = r2_angle - half_angle
    right_angle = r2_angle + half_angle

    left_radians = math.radians(left_angle)
    right_radians = math.radians(right_angle)

    left_x = R2_POSITION[0] + DETECTION_RANGE * math.cos(left_radians)
    left_y = R2_POSITION[1] + DETECTION_RANGE * math.sin(left_radians)

    right_x = R2_POSITION[0] + DETECTION_RANGE * math.cos(right_radians)
    right_y = R2_POSITION[1] + DETECTION_RANGE * math.sin(right_radians)

    cone_points = [
        R2_POSITION,
        (round(left_x), round(left_y)),
        (round(right_x), round(right_y))
    ]

    cone_surface = pygame.Surface(
        (WINDOW_WIDTH, WINDOW_HEIGHT),
        pygame.SRCALPHA
    )

    pygame.draw.polygon(
        cone_surface,
        (255, 60, 60, 65),
        cone_points
    )

    pygame.draw.lines(
        cone_surface,
        (255, 100, 100, 180),
        False,
        cone_points[1:] + cone_points[:2],
        2
    )

    screen.blit(cone_surface, (0, 0))


# ==========================================
# 11. R1 MOVEMENT FUNCTION
# ==========================================

def move_r1(mouse_position):

    # Get mouse coordinates

    mouse_x, mouse_y = mouse_position

    # Keep R1 inside the arena

    R1_POSITION[0] = max(
        arena.left + R1_RADIUS,
        min(mouse_x, arena.right - R1_RADIUS)
    )

    R1_POSITION[1] = max(
        arena.top + R1_RADIUS,
        min(mouse_y, arena.bottom - R1_RADIUS)
    )


# ==========================================
# 12. MAIN SIMULATION LOOP
# ==========================================

running = True

while running:

    delta_time = clock.tick(60) / 1000

    # --------------------------------------
    # CHECK USER INPUT
    # --------------------------------------

    for event in pygame.event.get():

        # Close window

        if event.type == pygame.QUIT:
            running = False

        # Left mouse button pressed

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse_x, mouse_y = event.pos

                # Calculate distance between mouse and R1

                distance = math.sqrt(
                    (mouse_x - R1_POSITION[0]) ** 2 +
                    (mouse_y - R1_POSITION[1]) ** 2
                )

                # Check whether mouse clicked on R1

                if distance <= R1_RADIUS:

                    r1_dragging = True

        # Mouse is moving

        if event.type == pygame.MOUSEMOTION:

            if r1_dragging:

                move_r1(event.pos)

        # Left mouse button released

        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:

                r1_dragging = False

    # --------------------------------------
    # UPDATE R2 ROTATION
    # --------------------------------------

    r2_angle += ROTATION_SPEED * delta_time

    r2_angle %= 360

    # --------------------------------------
    # DRAW EVERYTHING
    # --------------------------------------

    draw_arena()

    draw_field_of_vision()

    draw_r1()

    draw_r2()

    pygame.display.flip()


# ==========================================
# 13. CLOSE PYGAME
# ==========================================

pygame.quit()
sys.exit()
