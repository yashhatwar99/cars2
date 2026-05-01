import cv2
import numpy as np
import mss

sct = mss.mss()

monitor = {
    "top": 190,
    "left": 354,
    "width": 1212,
    "height": 680
}

def get_screen():
    img = np.array(sct.grab(monitor))

    if img is None:
        return None

    img = np.ascontiguousarray(img[:, :, :3])
    return img

def draw_score_region(frame):
    if frame is None:
        return None

    h, w = frame.shape[:2]

    top = 45
    bottom = 130
    left = 700
    right = 1060

    # rectangle
    cv2.rectangle(frame, (left, top), (right, bottom), (0,255,0), 2)

    # 4 corner dots
    cv2.circle(frame, (left, top), 5, (0,0,255), -1)
    cv2.circle(frame, (right, top), 5, (0,0,255), -1)
    cv2.circle(frame, (left, bottom), 5, (0,0,255), -1)
    cv2.circle(frame, (right, bottom), 5, (0,0,255), -1)

    return frame

while True:
    frame = get_screen()

    if frame is None:
        continue

    debug_frame = draw_score_region(frame)

    if debug_frame is not None:
        cv2.imshow("Score Region Debug", debug_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()