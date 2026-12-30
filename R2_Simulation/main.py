
import pygame
import math

pygame.init()

# ==================================================
# 1. SETUP
# ==================================================

WIDTH = 1100
HEIGHT = 750

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("R2 Security Simulation - Stage 8")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 24)
small_font = pygame.font.SysFont(None, 19)
large_font = pygame.font.SysFont(None, 65)

ARENA = pygame.Rect(50, 70, 1000, 600)

# Colours
BACKGROUND = (30, 30, 35)
WHITE = (240, 240, 240)
BLUE = (40, 120, 255)
GREEN = (40, 220, 80)
RED = (230, 50, 50)
YELLOW = (255, 210, 50)
GREY = (130, 130, 130)
DARK_GREY = (70, 70, 70)
PANEL = (45, 45, 52)

# ==================================================
# 2. ROBOT SETTINGS
# ==================================================

R1_START_POSITION = [250, 370]
R2_POSITION = [550, 370]

R1_POSITION = R1_START_POSITION.copy()

R1_RADIUS = 18
R2_RADIUS = 25

r2_angle = 0

ROTATION_SPEED = 45
TRACKING_SPEED = 120

FOV_ANGLE = 60
DETECTION_RANGE = 250

SCANNING = "SCANNING"
TRACKING = "TRACKING"
CAPTURED = "CAPTURED"

r2_state = SCANNING

CAPTURE_TIME = 5.0
capture_timer = 0.0

paused = False

# ==================================================
# 3. WALL SETTINGS
# ==================================================

walls = [
    [[450, 160], [450, 260]],
    [[500, 430], [650, 430]],
    [[300, 500], [420, 500]]
]

WALL_THICKNESS = 8
WALL_BLOCKING_DISTANCE = WALL_THICKNESS / 2 + 2

ENDPOINT_RADIUS = 10
WALL_SELECT_DISTANCE = 12
MIN_WALL_LENGTH = 20

# ==================================================
# 4. MOUSE INTERACTION VARIABLES
# ==================================================

dragging_r1 = False

active_wall = None
active_endpoint = None
dragging_wall = False

previous_mouse_position = None

drawing_wall = False
new_wall_start = None
new_wall_end = None

# ==================================================
# 5. GENERAL FUNCTIONS
# ==================================================

def draw_text(text, x, y, colour=WHITE, selected_font=font):

    surface = selected_font.render(text, True, colour)
    screen.blit(surface, (x, y))


def distance_between_points(p1, p2):

    return math.hypot(
        p2[0] - p1[0],
        p2[1] - p1[1]
    )


def clamp_to_arena(position):

    position[0] = max(
        ARENA.left,
        min(position[0], ARENA.right)
    )

    position[1] = max(
        ARENA.top,
        min(position[1], ARENA.bottom)
    )


def clamp_r1():

    R1_POSITION[0] = max(
        ARENA.left + R1_RADIUS,
        min(R1_POSITION[0], ARENA.right - R1_RADIUS)
    )

    R1_POSITION[1] = max(
        ARENA.top + R1_RADIUS,
        min(R1_POSITION[1], ARENA.bottom - R1_RADIUS)
    )


# ==================================================
# 6. WALL SELECTION FUNCTIONS
# ==================================================

def point_to_segment_distance(point, start, end):

    px, py = point
    x1, y1 = start
    x2, y2 = end

    dx = x2 - x1
    dy = y2 - y1

    length_squared = dx * dx + dy * dy

    if length_squared == 0:
        return distance_between_points(point, start)

    t = (
        (px - x1) * dx + (py - y1) * dy
    ) / length_squared

    t = max(0, min(1, t))

    closest = (
        x1 + t * dx,
        y1 + t * dy
    )

    return distance_between_points(point, closest)


def find_wall_endpoint(mouse_position):

    for wall_index, wall in enumerate(walls):

        for endpoint_index, endpoint in enumerate(wall):

            if distance_between_points(
                mouse_position,
                endpoint
            ) <= ENDPOINT_RADIUS + 3:

                return wall_index, endpoint_index

    return None


def find_wall_body(mouse_position):

    for wall_index, wall in enumerate(walls):

        distance = point_to_segment_distance(
            mouse_position,
            wall[0],
            wall[1]
        )

        if distance <= WALL_SELECT_DISTANCE:
            return wall_index

    return None


# ==================================================
# 7. LINE INTERSECTION FUNCTIONS
# ==================================================

def cross_product(a, b, c):

    return (
        (b[0] - a[0]) * (c[1] - a[1])
        -
        (b[1] - a[1]) * (c[0] - a[0])
    )


def point_on_segment(p, a, b):

    return (
        min(a[0], b[0]) - 0.000001
        <= p[0]
        <= max(a[0], b[0]) + 0.000001

        and

        min(a[1], b[1]) - 0.000001
        <= p[1]
        <= max(a[1], b[1]) + 0.000001
    )


def segments_intersect(a, b, c, d):

    o1 = cross_product(a, b, c)
    o2 = cross_product(a, b, d)
    o3 = cross_product(c, d, a)
    o4 = cross_product(c, d, b)

    if (
        ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0))
        and
        ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0))
    ):
        return True

    if abs(o1) < 0.000001 and point_on_segment(c, a, b):
        return True

    if abs(o2) < 0.000001 and point_on_segment(d, a, b):
        return True

    if abs(o3) < 0.000001 and point_on_segment(a, c, d):
        return True

    if abs(o4) < 0.000001 and point_on_segment(b, c, d):
        return True

    return False


def segment_to_segment_distance(a, b, c, d):

    if segments_intersect(a, b, c, d):
        return 0

    return min(
        point_to_segment_distance(a, c, d),
        point_to_segment_distance(b, c, d),
        point_to_segment_distance(c, a, b),
        point_to_segment_distance(d, a, b)
    )


# ==================================================
# 8. LINE OF SIGHT
# ==================================================

def check_line_of_sight():

    r2_point = tuple(R2_POSITION)
    r1_point = tuple(R1_POSITION)

    for wall in walls:

        wall_start = tuple(wall[0])
        wall_end = tuple(wall[1])

        distance = segment_to_segment_distance(
            r2_point,
            r1_point,
            wall_start,
            wall_end
        )

        if distance <= WALL_BLOCKING_DISTANCE:
            return False

    return True


# ==================================================
# 9. TARGET INFORMATION
# ==================================================

def get_target_info():

    dx = R1_POSITION[0] - R2_POSITION[0]
    dy = R1_POSITION[1] - R2_POSITION[1]

    distance = math.hypot(dx, dy)

    target_angle = math.degrees(
        math.atan2(dy, dx)
    )

    angle_difference = (
        target_angle - r2_angle + 180
    ) % 360 - 180

    visible = check_line_of_sight()

    return distance, target_angle, angle_difference, visible


# ==================================================
# 10. TRACKING
# ==================================================

def track_target(target_angle, delta_time):

    global r2_angle

    difference = (
        target_angle - r2_angle + 180
    ) % 360 - 180

    max_rotation = TRACKING_SPEED * delta_time

    if abs(difference) <= max_rotation:
        r2_angle = target_angle

    else:
        r2_angle += math.copysign(
            max_rotation,
            difference
        )

    r2_angle %= 360


# ==================================================
# 11. RESET FUNCTIONS
# ==================================================

def reset_simulation():

    global R1_POSITION
    global r2_angle
    global r2_state
    global capture_timer
    global paused

    R1_POSITION = R1_START_POSITION.copy()

    r2_angle = 0
    r2_state = SCANNING

    capture_timer = 0.0
    paused = False


def reset_capture():

    global r2_state
    global capture_timer

    r2_state = SCANNING
    capture_timer = 0.0


# ==================================================
# 12. DRAWING FUNCTIONS
# ==================================================

def draw_cone():

    cone_surface = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    left_angle = math.radians(
        r2_angle - FOV_ANGLE / 2
    )

    right_angle = math.radians(
        r2_angle + FOV_ANGLE / 2
    )

    left_point = (
        R2_POSITION[0] + DETECTION_RANGE * math.cos(left_angle),
        R2_POSITION[1] + DETECTION_RANGE * math.sin(left_angle)
    )

    right_point = (
        R2_POSITION[0] + DETECTION_RANGE * math.cos(right_angle),
        R2_POSITION[1] + DETECTION_RANGE * math.sin(right_angle)
    )

    pygame.draw.polygon(
        cone_surface,
        (255, 50, 50, 50),
        [R2_POSITION, left_point, right_point]
    )

    screen.blit(cone_surface, (0, 0))


def draw_walls():

    for wall_index, wall in enumerate(walls):

        colour = YELLOW if wall_index == active_wall else GREY

        pygame.draw.line(
            screen,
            colour,
            wall[0],
            wall[1],
            WALL_THICKNESS
        )

        for endpoint in wall:

            pygame.draw.circle(
                screen,
                WHITE,
                endpoint,
                ENDPOINT_RADIUS
            )

            pygame.draw.circle(
                screen,
                DARK_GREY,
                endpoint,
                5
            )

    if drawing_wall and new_wall_start and new_wall_end:

        pygame.draw.line(
            screen,
            YELLOW,
            new_wall_start,
            new_wall_end,
            WALL_THICKNESS
        )


def draw_line_of_sight(visible):

    colour = GREEN if visible else RED

    pygame.draw.line(
        screen,
        colour,
        R2_POSITION,
        R1_POSITION,
        2
    )


def draw_robots(detected):

    if r2_state == CAPTURED:
        r1_colour = RED
    elif detected:
        r1_colour = GREEN
    else:
        r1_colour = BLUE

    pygame.draw.circle(
        screen,
        r1_colour,
        R1_POSITION,
        R1_RADIUS
    )

    pygame.draw.circle(
        screen,
        RED,
        R2_POSITION,
        R2_RADIUS
    )

    heading_angle = math.radians(r2_angle)

    heading_end = (
        R2_POSITION[0] + 35 * math.cos(heading_angle),
        R2_POSITION[1] + 35 * math.sin(heading_angle)
    )

    pygame.draw.line(
        screen,
        WHITE,
        R2_POSITION,
        heading_end,
        3
    )


def draw_capture_timer():

    if r2_state == TRACKING:

        remaining = max(
            0,
            CAPTURE_TIME - capture_timer
        )

        draw_text(
            f"CAPTURE IN: {remaining:.1f}s",
            70,
            35,
            YELLOW
        )

        bar_x = 300
        bar_y = 40
        bar_width = 300
        bar_height = 14

        pygame.draw.rect(
            screen,
            DARK_GREY,
            (bar_x, bar_y, bar_width, bar_height)
        )

        progress = capture_timer / CAPTURE_TIME

        pygame.draw.rect(
            screen,
            YELLOW,
            (
                bar_x,
                bar_y,
                int(bar_width * progress),
                bar_height
            )
        )


def draw_control_panel():

    panel_rect = pygame.Rect(
        50,
        680,
        1000,
        55
    )

    pygame.draw.rect(
        screen,
        PANEL,
        panel_rect,
        border_radius=8
    )

    controls = [
        "SPACE: Pause",
        "R: Full reset",
        "C: Reset capture",
        "P: Reset R1 position",
        "X: Clear walls",
        "+ / -: Scan speed"
    ]

    x_position = 65

    for control in controls:

        draw_text(
            control,
            x_position,
            698,
            WHITE,
            small_font
        )

        x_position += 160


def draw_status_panel():

    draw_text(
        f"Mode: {r2_state}",
        60,
        10,
        YELLOW
    )

    draw_text(
        f"Scan speed: {ROTATION_SPEED:.0f} deg/s",
        270,
        10
    )

    draw_text(
        f"Tracking speed: {TRACKING_SPEED:.0f} deg/s",
        500,
        10
    )

    draw_text(
        f"Walls: {len(walls)}",
        800,
        10
    )

    if paused:

        draw_text(
            "PAUSED",
            900,
            40,
            YELLOW
        )


def draw_captured_message():

    if r2_state == CAPTURED:

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))

        message = large_font.render(
            "R1 CAPTURED",
            True,
            RED
        )

        message_rect = message.get_rect(
            center=(WIDTH // 2, HEIGHT // 2)
        )

        screen.blit(message, message_rect)

        subtitle = font.render(
            "Press C to restart capture or R to reset everything",
            True,
            WHITE
        )

        subtitle_rect = subtitle.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 55)
        )

        screen.blit(subtitle, subtitle_rect)


# ==================================================
# 13. MAIN SIMULATION LOOP
# ==================================================

running = True

while running:

    delta_time = clock.tick(60) / 1000

    mouse_position = pygame.mouse.get_pos()

    # --------------------------------------------------
    # EVENTS
    # --------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # KEYBOARD CONTROLS
        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE:
                paused = not paused

            elif event.key == pygame.K_r:
                reset_simulation()

            elif event.key == pygame.K_c:
                reset_capture()

            elif event.key == pygame.K_p:
                R1_POSITION = R1_START_POSITION.copy()

            elif event.key == pygame.K_x:
                walls.clear()

            elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                ROTATION_SPEED = min(180, ROTATION_SPEED + 5)

            elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                ROTATION_SPEED = max(5, ROTATION_SPEED - 5)

        # MOUSE CLICK
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                distance_to_r1 = distance_between_points(
                    mouse_position,
                    R1_POSITION
                )

                if distance_to_r1 <= R1_RADIUS + 5:

                    dragging_r1 = True

                else:

                    endpoint_selection = find_wall_endpoint(
                        mouse_position
                    )

                    if endpoint_selection is not None:

                        active_wall, active_endpoint = endpoint_selection

                    else:

                        wall_selection = find_wall_body(
                            mouse_position
                        )

                        if wall_selection is not None:

                            active_wall = wall_selection
                            dragging_wall = True
                            previous_mouse_position = mouse_position

                        elif ARENA.collidepoint(mouse_position):

                            drawing_wall = True

                            new_wall_start = list(mouse_position)
                            new_wall_end = list(mouse_position)

                            active_wall = None

            elif event.button == 3:

                endpoint_selection = find_wall_endpoint(
                    mouse_position
                )

                if endpoint_selection is not None:

                    walls.pop(endpoint_selection[0])

                else:

                    wall_selection = find_wall_body(
                        mouse_position
                    )

                    if wall_selection is not None:
                        walls.pop(wall_selection)

                active_wall = None
                active_endpoint = None
                dragging_wall = False

        # MOUSE MOVEMENT
        if event.type == pygame.MOUSEMOTION:

            if dragging_r1:

                R1_POSITION = list(mouse_position)
                clamp_r1()

            elif active_wall is not None and active_endpoint is not None:

                new_position = list(mouse_position)
                clamp_to_arena(new_position)

                walls[active_wall][active_endpoint] = new_position

            elif dragging_wall and active_wall is not None:

                dx = mouse_position[0] - previous_mouse_position[0]
                dy = mouse_position[1] - previous_mouse_position[1]

                for endpoint in walls[active_wall]:

                    endpoint[0] += dx
                    endpoint[1] += dy

                    endpoint[0] = max(
                        ARENA.left,
                        min(endpoint[0], ARENA.right)
                    )

                    endpoint[1] = max(
                        ARENA.top,
                        min(endpoint[1], ARENA.bottom)
                    )

                previous_mouse_position = mouse_position

            elif drawing_wall:

                new_wall_end = [
                    max(ARENA.left, min(mouse_position[0], ARENA.right)),
                    max(ARENA.top, min(mouse_position[1], ARENA.bottom))
                ]

        # MOUSE RELEASE
        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:

                if drawing_wall:

                    wall_length = distance_between_points(
                        new_wall_start,
                        new_wall_end
                    )

                    if wall_length >= MIN_WALL_LENGTH:

                        walls.append([
                            new_wall_start.copy(),
                            new_wall_end.copy()
                        ])

                    drawing_wall = False
                    new_wall_start = None
                    new_wall_end = None

                dragging_r1 = False
                active_endpoint = None
                dragging_wall = False

    # --------------------------------------------------
    # SIMULATION UPDATE
    # --------------------------------------------------

    if not paused and r2_state != CAPTURED:

        distance, target_angle, angle_difference, visible = get_target_info()

        if r2_state == SCANNING:

            r2_angle += ROTATION_SPEED * delta_time
            r2_angle %= 360

            distance, target_angle, angle_difference, visible = get_target_info()

            within_range = distance <= DETECTION_RANGE
            within_fov = abs(angle_difference) <= FOV_ANGLE / 2

            if within_range and within_fov and visible:

                r2_state = TRACKING
                capture_timer = 0.0

        elif r2_state == TRACKING:

            within_range = distance <= DETECTION_RANGE

            if not within_range or not visible:

                r2_state = SCANNING
                capture_timer = 0.0

            else:

                track_target(target_angle, delta_time)

                capture_timer += delta_time

                if capture_timer >= CAPTURE_TIME:

                    capture_timer = CAPTURE_TIME
                    r2_state = CAPTURED

    # --------------------------------------------------
    # DETECTION STATUS
    # --------------------------------------------------

    distance, target_angle, angle_difference, visible = get_target_info()

    if r2_state in (TRACKING, CAPTURED):

        detected = True

    else:

        within_range = distance <= DETECTION_RANGE
        within_fov = abs(angle_difference) <= FOV_ANGLE / 2

        detected = within_range and within_fov and visible

    # --------------------------------------------------
    # DRAWING
    # --------------------------------------------------

    screen.fill(BACKGROUND)

    pygame.draw.rect(
        screen,
        WHITE,
        ARENA,
        2
    )

    draw_cone()
    draw_walls()
    draw_line_of_sight(visible)
    draw_robots(detected)

    draw_capture_timer()
    draw_status_panel()
    draw_control_panel()
    draw_captured_message()

    pygame.display.flip()


pygame.quit()
