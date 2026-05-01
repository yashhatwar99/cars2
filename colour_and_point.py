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
    img = np.ascontiguousarray(img[:, :, :3])
    return img

def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        frame = param
        b, g, r = frame[y, x]
        print(f"Clicked at: ({x}, {y})  Color (RGB): ({r}, {g}, {b})")

while True:
    frame = get_screen()

    cv2.imshow("Click to get color", frame)

    # pass current frame to callback
    cv2.setMouseCallback("Click to get color", mouse_callback, frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()