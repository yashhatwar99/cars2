import cv2
import numpy as np
import mss

sct = mss.mss()

def get_screen():
    monitor = sct.monitors[1]   # full screen
    
    img = np.array(sct.grab(monitor))   # capture screen
    
    img = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)   # convert to grayscale
    
    img = cv2.resize(img, (84, 84))   # resize
    
    return img

while True:
    frame = get_screen()
    
    cv2.imshow("AI View", frame)   # show processed image
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()