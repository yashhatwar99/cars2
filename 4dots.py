import numpy as np
import cv2

# Create full screen black image
screen_width = 1920   # change if needed
screen_height = 1080  # change if needed

img = np.zeros((screen_height, screen_width, 3), dtype=np.uint8)

# Dot color (green)
color = (0, 255, 0)

# Dot size
radius = 2

# Draw 4 corner dots
cv2.circle(img, (354,190), radius, color, -1)  # top-left
cv2.circle(img, (screen_width-354, 190), radius, color, -1)  # top-right
cv2.circle(img, (354, screen_height-210), radius, color, -1)  # bottom-left
cv2.circle(img, (screen_width-354, screen_height-210), radius, color, -1)  # bottom-right

# Fullscreen window
cv2.namedWindow("Guide", cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty("Guide", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

while True:
    cv2.imshow("Guide", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()