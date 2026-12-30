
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
GREEN = (50, 220, 100)
WALL_COLOUR = (130, 130, 140)
WALL_BORDER = (210, 210, 220)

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

r1_dragging = False

# ==========================================
# 7. WALL SETTINGS
# ==========================================

# Stores all the walls in the arena

walls = []

# Determines whether we are currently drawing a wall

wall_drawing = False

# Starting point of a new wall

wall_start = None

# Current preview of the wall

wall_preview = None

MIN_WALL_SIZE = 10

# ==========================================
# 8. R2 ROTATION SETTINGS
# ==========================================

r2_angle = 0

ROTATION_SPEED = 45

FOV_ANGLE = 60

DETECTION_RANGE = 250

# ==========================================
# 9. FONTS
# ==========================================

font = pygame.font.SysFont("Arial", 22)
small_font = pygame.font.SysFont("Arial", 16)

# ==========================================
# 10. DRAWING FUNCTIONS
# ==========================================

def draw_arena():

    screen.fill(DARK_GREY)

    pygame.draw.rect(screen, WHITE, arena, 3)

    label = font.render("SIMULATION ARENA", True, WHITE)

    screen.blit(label, (ARENA_MARGIN, 15))


def draw_r1(detected):

    if detected:
        r1_colour = GREEN
    else:
        r1_colour = BLUE

    pygame.draw.circle(
        screen,
        r1_colour,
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
# 11. FIELD OF VISION FUNCTION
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
# 12. R1 MOVEMENT FUNCTION
# ==========================================

def move_r1(mouse_position):

    mouse_x, mouse_y = mouse_position

    R1_POSITION[0] = max(
        arena.left + R1_RADIUS,
        min(mouse_x, arena.right - R1_RADIUS)
    )

    R1_POSITION[1] = max(
        arena.top + R1_RADIUS,
        min(mouse_y, arena.bottom - R1_RADIUS)
    )


# ==========================================
# 13. WALL CREATION FUNCTIONS
# ==========================================

def get_wall_rect(start, end):

    # Find the top-left corner

    left = min(start[0], end[0])
    top = min(start[1], end[1])

    # Calculate width and height

    width = abs(end[0] - start[0])
    height = abs(end[1] - start[1])

    return pygame.Rect(left, top, width, height)


def clamp_to_arena(position):

    # Keep the mouse position inside the arena

    x = max(arena.left, min(position[0], arena.right))
    y = max(arena.top, min(position[1], arena.bottom))

    return (x, y)


def draw_walls():

    # Draw all existing walls

    for wall in walls:

        pygame.draw.rect(
            screen,
            WALL_COLOUR,
            wall
        )

        pygame.draw.rect(
            screen,
            WALL_BORDER,
            wall,
            2
        )

    # Draw wall preview while creating a wall

    if wall_preview is not None:

        pygame.draw.rect(
            screen,
            (180, 180, 100),
            wall_preview,
            2
        )


def create_wall(start, end):

    wall = get_wall_rect(start, end)

    # Only create walls larger than the minimum size

    if wall.width >= MIN_WALL_SIZE and wall.height >= MIN_WALL_SIZE:

        walls.append(wall)


def delete_wall(mouse_position):

    # Check walls in reverse order so the topmost
    # wall is deleted first

    for wall in reversed(walls):

        if wall.collidepoint(mouse_position):

            walls.remove(wall)

            break


# ==========================================
# 14. LINE OF SIGHT FUNCTION
# ==========================================

def check_line_of_sight():

    # Create a line from R2 to R1

    start = R2_POSITION
    end = R1_POSITION

    # Check whether the line intersects any wall

    for wall in walls:

        intersection = wall.clipline(start, end)

        # If an intersection exists, vision is blocked

        if intersection:

            return False

    # No walls intersect the line

    return True


# ==========================================
# 15. DETECTION ALGORITHM
# ==========================================

def check_detection():

    # --------------------------------------
    # CONDITION 1: DISTANCE
    # --------------------------------------

    dx = R1_POSITION[0] - R2_POSITION[0]
    dy = R1_POSITION[1] - R2_POSITION[1]

    distance = math.sqrt(dx**2 + dy**2)

    within_range = distance <= DETECTION_RANGE

    # --------------------------------------
    # CONDITION 2: ANGLE
    # --------------------------------------

    target_angle = math.degrees(math.atan2(dy, dx))

    angle_difference = (
        target_angle - r2_angle + 180
    ) % 360 - 180

    within_fov = abs(angle_difference) <= FOV_ANGLE / 2

    # --------------------------------------
    # CONDITION 3: LINE OF SIGHT
    # --------------------------------------

    visible = check_line_of_sight()

    # --------------------------------------
    # FINAL DETECTION RESULT
    # --------------------------------------

    detected = within_range and within_fov and visible

    return detected, distance, angle_difference, visible


# ==========================================
# 16. DRAW LINE OF SIGHT
# ==========================================

def draw_line_of_sight(visible):

    if visible:
        line_colour = GREEN
    else:
        line_colour = RED

    pygame.draw.line(
        screen,
        line_colour,
        R2_POSITION,
        R1_POSITION,
        2
    )


# ==========================================
# 17. DETECTION INFORMATION
# ==========================================

def draw_detection_info(detected, distance, angle_difference, visible):

    if detected:
        status_text = "DETECTED"
        status_colour = GREEN
    else:
        status_text = "NOT DETECTED"
        status_colour = RED

    status_label = font.render(
        status_text,
        True,
        status_colour
    )

    screen.blit(status_label, (750, 15))

    distance_text = small_font.render(
        f"Distance: {distance:.1f} px",
        True,
        WHITE
    )

    screen.blit(distance_text, (750, 45))

    angle_text = small_font.render(
        f"Angle difference: {angle_difference:.1f} deg",
        True,
        WHITE
    )

    screen.blit(angle_text, (750, 70))

    # Display line of sight status

    if visible:
        visibility_text = "Line of sight: CLEAR"
        visibility_colour = GREEN
    else:
        visibility_text = "Line of sight: BLOCKED"
        visibility_colour = RED

    visibility_label = small_font.render(
        visibility_text,
        True,
        visibility_colour
    )

    screen.blit(visibility_label, (750, 95))

    # Display number of walls

    wall_text = small_font.render(
        f"Number of walls: {len(walls)}",
        True,
        WHITE
    )

    screen.blit(wall_text, (750, 120))


# ==========================================
# 18. MAIN SIMULATION LOOP
# ==========================================

running = True

while running:

    delta_time = clock.tick(60) / 1000

    # --------------------------------------
    # CHECK USER INPUT
    # --------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # LEFT CLICK: Select R1 or start drawing a wall

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse_x, mouse_y = event.pos

                # Check if R1 was clicked

                distance_to_r1 = math.sqrt(
                    (mouse_x - R1_POSITION[0]) ** 2 +
                    (mouse_y - R1_POSITION[1]) ** 2
                )

                if distance_to_r1 <= R1_RADIUS:

                    r1_dragging = True

                elif arena.collidepoint(event.pos):

                    # Start creating a wall

                    wall_drawing = True

                    wall_start = clamp_to_arena(event.pos)

        # RIGHT CLICK: Delete a wall

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 3:

                delete_wall(event.pos)

        # MOUSE MOVEMENT

        if event.type == pygame.MOUSEMOTION:

            if r1_dragging:

                move_r1(event.pos)

            elif wall_drawing:

                current_position = clamp_to_arena(event.pos)

                wall_preview = get_wall_rect(
                    wall_start,
                    current_position
                )

        # MOUSE BUTTON RELEASED

        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:

                # Stop dragging R1

                r1_dragging = False

                # Finish drawing wall

                if wall_drawing:

                    wall_end = clamp_to_arena(event.pos)

                    create_wall(
                        wall_start,
                        wall_end
                    )

                    wall_drawing = False

                    wall_start = None
                    wall_preview = None

    # --------------------------------------
    # UPDATE R2 ROTATION
    # --------------------------------------

    r2_angle += ROTATION_SPEED * delta_time

    r2_angle %= 360

    # --------------------------------------
    # CHECK DETECTION
    # --------------------------------------

    detected, distance, angle_difference, visible = check_detection()

    # --------------------------------------
    # DRAW EVERYTHING
    # --------------------------------------

    draw_arena()

    draw_field_of_vision()

    draw_walls()

    draw_line_of_sight(visible)

    draw_r1(detected)

    draw_r2()

    draw_detection_info(
        detected,
        distance,
        angle_difference,
        visible
    )

    pygame.display.flip()


# ==========================================
# 19. CLOSE PYGAME
# ==========================================

pygame.quit()
sys.exit()
