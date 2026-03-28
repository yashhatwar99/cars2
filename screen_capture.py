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
    img = img[:, :, :3]
    img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    img = cv2.resize(img, (84, 84))
    img = img / 255.0
    return img