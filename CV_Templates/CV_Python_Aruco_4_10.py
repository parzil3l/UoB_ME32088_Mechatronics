"""
This script detects ArUco markers and displays their IDs on the camera image.
It requires OpenCV 4.7 or newer, including OpenCV 5, and uses ArucoDetector.

@author: ioannisgeorgilas
"""

import cv2
import cv2.aruco as aruco
import logging
import time # We will use this to ensure a steady processing rate

logging.basicConfig(level=logging.INFO)

# Define the ArUco dictionary and parameters
aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_4X4_50)
parameters = aruco.DetectorParameters()
detector = aruco.ArucoDetector(aruco_dict, parameters)

# Define a processing rate in milliseconds (e.g., 0.25 means 4 frames per second).
processing_period = 0.25

# Create the camera window
cv2.namedWindow("Frame", cv2.WINDOW_AUTOSIZE)

# Start capturing video
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    logging.error("Could not open camera 0")
    raise SystemExit(1)
logging.info("Camera 0 opened")

# Set the starting time
start_time = time.time()
fps = 0
last_logged_marker_ids = None

while True:
    # Capture frame-by-frame
    ret, frame = cap.read()
    if not ret:
        logging.error("Could not read a frame from camera 0; exiting")
        break

    # Convert frame to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect markers
    corners, ids, rejectedImgPoints = detector.detectMarkers(gray)
    marker_ids = tuple(sorted(int(marker_id) for marker_id in ids.flatten())) if ids is not None else ()
    overlay_lines = [
        f"Detected ArUco marker IDs: {marker_ids}" if marker_ids
        else "No ArUco markers detected"
    ]
    if marker_ids != last_logged_marker_ids:
        if marker_ids:
            logging.info("Detected ArUco marker IDs: %s", marker_ids)
        elif last_logged_marker_ids:
            logging.info("No ArUco markers detected")
        last_logged_marker_ids = marker_ids

    # Draw detected markers when present
    # (when nothing is detected ids is None in OpenCV 4 but an empty array in OpenCV 5, so we check the corners)
    if len(corners) > 0:
        frame = aruco.drawDetectedMarkers(frame, corners, ids)

    # Add the frame rate to the image
    cv2.putText(frame, f"CAMERA FPS: {fps:.2f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(frame, f"PROCESSING FPS: {1/processing_period:.2f}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Show current marker detection output in the camera window
    for line_index, line in enumerate(overlay_lines):
        y_position = 90 + line_index * 25
        cv2.putText(frame, line, (10, y_position), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
        cv2.putText(frame, line, (10, y_position), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

    # Display the resulting frame
    cv2.imshow('Frame', frame)

    # Break the loop on 'q' key press
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    # Ensure a steady processing rate
    elapsed_time = time.time() - start_time
    fps = 1 / elapsed_time
    if elapsed_time < processing_period:
        time.sleep(processing_period - elapsed_time)
    start_time = time.time()



# When everything is done, release the capture and close windows
cap.release()
cv2.destroyAllWindows()
logging.info("Camera capture stopped")