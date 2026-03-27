import cv2
def process_frame(frame):
    # crop first (important)
    h, w = frame.shape[:2]
    frame = frame[int(h*0.25):int(h*0.75), int(w*0.05):int(w*0.95)]

    # grayscale
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # resize
    frame = cv2.resize(frame, (84, 84))

    # normalize
    frame = frame / 255.0

    return frame

