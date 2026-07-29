# queue_tracker.py — estimate cafeteria queue size via webcam (OpenCV) or mock mode.

import random


def status_from_count(count: int):
    """Map a head count to a status label and estimated wait (minutes)."""
    if count <= 5:
        label, color = "🟢 Low", "#2E9E5B"
    elif count <= 15:
        label, color = "🟡 Moderate", "#E0A800"
    else:
        label, color = "🔴 High", "#D64545"
    wait = round(count * 1.2)
    return label, color, wait


def mock_count(seed_slider=None):
    """Return a simulated head count. If a slider value is passed, use it."""
    if seed_slider is not None:
        return int(seed_slider)
    return random.randint(0, 22)


def live_count():
    """
    Capture one frame from the default webcam and count faces via Haar cascade.
    Returns (count, error_message). count is None if capture failed.
    """
    try:
        import cv2
    except Exception:
        return None, "opencv-python is not installed."

    cap = None
    try:
        cap = cv2.VideoCapture(0)
        if not cap or not cap.isOpened():
            return None, "No camera available (or permission denied)."

        ok, frame = cap.read()
        if not ok or frame is None:
            return None, "Could not read a frame from the camera."

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        cascade = cv2.CascadeClassifier(cascade_path)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        return len(faces), None
    except Exception as e:
        return None, f"Camera error: {e}"
    finally:
        if cap is not None:
            cap.release()
