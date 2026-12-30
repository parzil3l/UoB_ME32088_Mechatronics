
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
# 6. R2 ROTATION SETTINGS
# ==========================================

# Current direction of R2, in degrees

r2_angle = 0

# Rotation speed in degrees per second

ROTATION_SPEED = 45

# Total width of the field of vision

FOV_ANGLE = 60

# Maximum detection distance in pixels

DETECTION_RANGE = 250


# ==========================================
# 7. FONTS
# ==========================================

font = pygame.font.SysFont("Arial", 22)
small_font = pygame.font.SysFont("Arial", 16)


# ==========================================
# 8. DRAWING FUNCTIONS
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

    # Draw the turret body

    pygame.draw.circle(
        screen,
        RED,
        R2_POSITION,
        R2_RADIUS
    )

    # Draw a small line indicating the direction R2 is facing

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
# 9. FIELD OF VISION FUNCTION
# ==========================================

def draw_field_of_vision():

    # Half of the total field-of-vision angle

    half_angle = FOV_ANGLE / 2

    # Calculate the two boundary angles

    left_angle = r2_angle - half_angle
    right_angle = r2_angle + half_angle

    # Convert degrees into radians

    left_radians = math.radians(left_angle)
    right_radians = math.radians(right_angle)

    # Calculate the left boundary point

    left_x = R2_POSITION[0] + DETECTION_RANGE * math.cos(left_radians)
    left_y = R2_POSITION[1] + DETECTION_RANGE * math.sin(left_radians)

    # Calculate the right boundary point

    right_x = R2_POSITION[0] + DETECTION_RANGE * math.cos(right_radians)
    right_y = R2_POSITION[1] + DETECTION_RANGE * math.sin(right_radians)

    # Define the three corners of the triangle

    cone_points = [
        R2_POSITION,
        (round(left_x), round(left_y)),
        (round(right_x), round(right_y))
    ]

    # Create a transparent surface

    cone_surface = pygame.Surface(
        (WINDOW_WIDTH, WINDOW_HEIGHT),
        pygame.SRCALPHA
    )

    # Draw a translucent cone

    pygame.draw.polygon(
        cone_surface,
        (255, 60, 60, 65),
        cone_points
    )

    # Draw the boundary lines

    pygame.draw.lines(
        cone_surface,
        (255, 100, 100, 180),
        False,
        cone_points[1:] + cone_points[:2],
        2
    )

    # Display the cone on the main screen

    screen.blit(cone_surface, (0, 0))


# ==========================================
# 10. MAIN SIMULATION LOOP
# ==========================================

running = True

while running:

    # Calculate time passed since previous frame

    delta_time = clock.tick(60) / 1000

    # --------------------------------------
    # CHECK USER INPUT
    # --------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    # --------------------------------------
    # UPDATE R2 ROTATION
    # --------------------------------------

    r2_angle += ROTATION_SPEED * delta_time

    # Keep angle between 0 and 360 degrees

    r2_angle %= 360

    # --------------------------------------
    # DRAW EVERYTHING
    # --------------------------------------

    draw_arena()

    draw_field_of_vision()

    draw_r1()

    draw_r2()

    # Update display

    pygame.display.flip()


# ==========================================
# 11. CLOSE PYGAME
# ==========================================

pygame.quit()
sys.exit()
