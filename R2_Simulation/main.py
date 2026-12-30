
import pygame
import math

pygame.init()

# ==================================================
# 1. SETUP
# ==================================================

WIDTH = 1000
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("R2 Security Simulation")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 25)
small_font = pygame.font.SysFont(None, 19)
large_font = pygame.font.SysFont(None, 65)

ARENA = pygame.Rect(50, 50, 900, 600)

BACKGROUND = (30, 30, 35)
WHITE = (240, 240, 240)
BLUE = (40, 120, 255)
GREEN = (40, 220, 80)
RED = (230, 50, 50)
YELLOW = (255, 210, 50)
GREY = (130, 130, 130)
DARK_GREY = (70, 70, 70)

# ==================================================
# 2. ROBOT SETTINGS
# ==================================================

R1_POSITION = [250, 350]
R1_RADIUS = 18

R2_POSITION = [700, 350]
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

# ==================================================
# 3. WALL SETTINGS
# ==================================================

# Each wall consists of two endpoints.
walls = [
    [[450, 160], [450, 260]],
    [[500, 430], [650, 430]],
    [[300, 500], [420, 500]]
]

WALL_THICKNESS = 8

# Detection uses the wall's visible thickness.
# The extra 2 pixels provide a small safety margin.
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

# New wall creation
drawing_wall = False
new_wall_start = None
new_wall_end = None

# ==================================================
# 5. GENERAL FUNCTIONS
# ==================================================

def draw_text(text, x, y, colour=WHITE):
    surface = font.render(text, True, colour)
    screen.blit(surface, (x, y))


def distance_between_points(p1, p2):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    return math.hypot(dx, dy)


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

    closest_point = (
        x1 + t * dx,
        y1 + t * dy
    )

    return distance_between_points(point, closest_point)


def find_wall_endpoint(mouse_position):

    # Check endpoints before wall bodies.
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
# 7. RELIABLE LINE INTERSECTION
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

    # General intersection
    if (
        ((o1 > 0 and o2 < 0) or (o1 < 0 and o2 > 0))
        and
        ((o3 > 0 and o4 < 0) or (o3 < 0 and o4 > 0))
    ):
        return True

    # Handle endpoints and collinear segments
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

    # If the segments cross, distance is zero.
    if segments_intersect(a, b, c, d):
        return 0

    # Otherwise find the shortest endpoint-to-segment distance.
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

        # The wall blocks vision if the viewing line
        # intersects its visible thickness.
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
# 10. TRACKING FUNCTION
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
# 11. DRAWING FUNCTIONS
# ==================================================

def draw_cone():

    cone_surface = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    half_angle = FOV_ANGLE / 2

    left_angle = math.radians(r2_angle - half_angle)
    right_angle = math.radians(r2_angle + half_angle)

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

        if wall_index == active_wall:
            colour = YELLOW
        else:
            colour = GREY

        pygame.draw.line(
            screen,
            colour,
            wall[0],
            wall[1],
            WALL_THICKNESS
        )

        # Draw draggable endpoints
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

    # Preview of a wall being created
    if drawing_wall and new_wall_start and new_wall_end:

        pygame.draw.line(
            screen,
            YELLOW,
            new_wall_start,
            new_wall_end,
            WALL_THICKNESS
        )

        pygame.draw.circle(
            screen,
            WHITE,
            new_wall_start,
            6
        )

        pygame.draw.circle(
            screen,
            WHITE,
            new_wall_end,
            6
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

        remaining_time = max(
            0,
            CAPTURE_TIME - capture_timer
        )

        draw_text(
            f"CAPTURE IN: {remaining_time:.1f}s",
            60,
            40,
            YELLOW
        )

        bar_x = 300
        bar_y = 42
        bar_width = 300
        bar_height = 15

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


def draw_captured_message():

    if r2_state == CAPTURED:

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 160))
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
            "Security system activated",
            True,
            WHITE
        )

        subtitle_rect = subtitle.get_rect(
            center=(WIDTH // 2, HEIGHT // 2 + 55)
        )

        screen.blit(subtitle, subtitle_rect)


def draw_information(detected, distance, angle_difference, visible):

    status = "DETECTED" if detected else "NOT DETECTED"
    status_colour = GREEN if detected else RED

    draw_text(
        f"Mode: {r2_state}",
        60, 10, YELLOW
    )

    draw_text(
        f"Detection: {status}",
        270, 10, status_colour
    )

    draw_text(
        f"Distance: {distance:.1f}",
        480, 10
    )

    draw_text(
        f"Angle difference: {angle_difference:.1f}",
        650, 10
    )

    visibility_text = "CLEAR" if visible else "BLOCKED"
    visibility_colour = GREEN if visible else RED

    draw_text(
        f"Line of sight: {visibility_text}",
        60, 665, visibility_colour
    )

    draw_text(
        f"Walls: {len(walls)}",
        270, 665
    )

    instructions = (
        "Drag endpoints | Drag wall centre | "
        "Left-drag empty space to add | Right-click to delete"
    )

    screen.blit(
        small_font.render(instructions, True, WHITE),
        (380, 668)
    )


# ==================================================
# 12. MAIN SIMULATION LOOP
# ==================================================

running = True

while running:

    delta_time = clock.tick(60) / 1000
    mouse_position = pygame.mouse.get_pos()

    # --------------------------------------------------
    # MOUSE EVENTS
    # --------------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # LEFT CLICK
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                distance_to_r1 = distance_between_points(
                    mouse_position,
                    R1_POSITION
                )

                # Priority 1: select R1
                if distance_to_r1 <= R1_RADIUS + 5:

                    dragging_r1 = True

                else:

                    # Priority 2: select a wall endpoint
                    endpoint_selection = find_wall_endpoint(
                        mouse_position
                    )

                    if endpoint_selection is not None:

                        active_wall, active_endpoint = endpoint_selection
                        dragging_wall = False

                    else:

                        # Priority 3: select a wall body
                        wall_selection = find_wall_body(
                            mouse_position
                        )

                        if wall_selection is not None:

                            active_wall = wall_selection
                            dragging_wall = True
                            previous_mouse_position = mouse_position

                        else:

                            # Priority 4: start drawing a new wall
                            if ARENA.collidepoint(mouse_position):

                                drawing_wall = True

                                new_wall_start = [
                                    mouse_position[0],
                                    mouse_position[1]
                                ]

                                new_wall_end = [
                                    mouse_position[0],
                                    mouse_position[1]
                                ]

                            active_wall = None
                            active_endpoint = None
                            dragging_wall = False

        # RIGHT CLICK: DELETE WALL
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 3:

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

                R1_POSITION[0] = mouse_position[0]
                R1_POSITION[1] = mouse_position[1]

                clamp_r1()

            elif active_wall is not None and active_endpoint is not None:

                # Move individual endpoint
                new_position = [
                    mouse_position[0],
                    mouse_position[1]
                ]

                clamp_to_arena(new_position)

                walls[active_wall][active_endpoint] = new_position

            elif dragging_wall and active_wall is not None:

                # Move entire wall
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

                # Update new wall preview
                new_wall_end = [
                    max(ARENA.left, min(mouse_position[0], ARENA.right)),
                    max(ARENA.top, min(mouse_position[1], ARENA.bottom))
                ]

        # RELEASE LEFT MOUSE BUTTON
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
    # R2 SCANNING AND TRACKING
    # --------------------------------------------------

    if r2_state != CAPTURED:

        distance, target_angle, angle_difference, visible = get_target_info()

        if r2_state == SCANNING:

            # Rotate while searching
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

            # Immediately lose target if blocked or out of range
            if not within_range or not visible:

                r2_state = SCANNING
                capture_timer = 0.0

            else:

                track_target(target_angle, delta_time)

                # Increase timer only while continuously visible
                capture_timer += delta_time

                if capture_timer >= CAPTURE_TIME:

                    capture_timer = CAPTURE_TIME
                    r2_state = CAPTURED

    # --------------------------------------------------
    # FINAL DETECTION STATUS
    # --------------------------------------------------

    distance, target_angle, angle_difference, visible = get_target_info()

    if r2_state == TRACKING or r2_state == CAPTURED:

        detected = True

    else:

        within_range = distance <= DETECTION_RANGE
        within_fov = abs(angle_difference) <= FOV_ANGLE / 2

        detected = within_range and within_fov and visible

    # --------------------------------------------------
    # DRAW EVERYTHING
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

    draw_information(
        detected,
        distance,
        angle_difference,
        visible
    )

    draw_captured_message()

    pygame.display.flip()


pygame.quit()
