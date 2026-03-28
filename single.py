import cv2
import numpy as np
import mss
import torch
import torch.nn as nn
import torch.nn.functional as F
import time
import keyboard

# -----------------------------
# MODEL
# -----------------------------
class SimpleNN(nn.Module):
    def __init__(self):
        super(SimpleNN, self).__init__()

        self.fc1 = nn.Linear(7056, 256)
        self.fc2 = nn.Linear(256, 128)
        self.fc3 = nn.Linear(128, 3)

    def forward(self, x):
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return F.softmax(x, dim=1)

model = SimpleNN()

# -----------------------------
# SCREEN CAPTURE
# -----------------------------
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
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (84, 84))
    normalized = resized / 255.0
    return normalized, img  # return both (processed + original)

# -----------------------------
# ACTION CONTROL
# -----------------------------
def take_action(action):
    keyboard.release('left')
    keyboard.release('right')

    if action == 0:
        keyboard.press('left')
    elif action == 1:
        keyboard.press('right')
    # 2 = no action

# -----------------------------
# SCORE DETECTION (placeholder)
# -----------------------------
def get_score(frame):
    # TODO: replace with real score detection
    return None

# -----------------------------
# MAIN LOOP
# -----------------------------
state = "PLAYING"
prev_score = 0
death_time = 0

while True:
    start = time.time()

    processed_frame, original_frame = get_screen()

    current_score = get_score(original_frame)

    if state == "PLAYING":

        # detect game over
        if current_score is None or current_score < prev_score:
            print("Game Over detected")

            state = "DEAD"
            death_time = time.time()

            keyboard.release('left')
            keyboard.release('right')

        else:
            # normal play
            flat = processed_frame.flatten()
            tensor = torch.tensor(flat, dtype=torch.float32).unsqueeze(0)

            output = model(tensor)
            action = torch.argmax(output).item()

            take_action(action)

        if current_score is not None:
            prev_score = current_score

    elif state == "DEAD":
        # do nothing
        if time.time() - death_time > 2:
            state = "RESTART"

    elif state == "RESTART":
        keyboard.press('space')
        keyboard.release('space')

        prev_score = 0
        state = "PLAYING"

    # maintain 0.1 sec interval
    time.sleep(max(0, 0.1 - (time.time() - start)))import cv2
import numpy as np
import mss
import torch
import torch.nn as nn
import torch.nn.functional as F
import time
import keyboard

# -----------------------------
# MODEL
# -----------------------------
class SimpleNN(nn.Module):
    def __init__(self):
        super(SimpleNN, self).__init__()

        self.fc1 = nn.Linear(7056, 256)
        self.fc2 = nn.Linear(256, 128)
        self.fc3 = nn.Linear(128, 3)

    def forward(self, x):
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return F.softmax(x, dim=1)

model = SimpleNN()

# -----------------------------
# SCREEN CAPTURE
# -----------------------------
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
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (84, 84))
    normalized = resized / 255.0
    return normalized, img  # return both (processed + original)

# -----------------------------
# ACTION CONTROL
# -----------------------------
def take_action(action):
    keyboard.release('left')
    keyboard.release('right')

    if action == 0:
        keyboard.press('left')
    elif action == 1:
        keyboard.press('right')
    # 2 = no action

# -----------------------------
# SCORE DETECTION (placeholder)
# -----------------------------
def get_score(frame):
    # TODO: replace with real score detection
    return None

# -----------------------------
# MAIN LOOP
# -----------------------------
state = "PLAYING"
prev_score = 0
death_time = 0

while True:
    start = time.time()

    processed_frame, original_frame = get_screen()

    current_score = get_score(original_frame)

    if state == "PLAYING":

        # detect game over
        if current_score is None or current_score < prev_score:
            print("Game Over detected")

            state = "DEAD"
            death_time = time.time()

            keyboard.release('left')
            keyboard.release('right')

        else:
            # normal play
            flat = processed_frame.flatten()
            tensor = torch.tensor(flat, dtype=torch.float32).unsqueeze(0)

            output = model(tensor)
            action = torch.argmax(output).item()

            take_action(action)

        if current_score is not None:
            prev_score = current_score

    elif state == "DEAD":
        # do nothing
        if time.time() - death_time > 2:
            state = "RESTART"

    elif state == "RESTART":
        keyboard.press('space')
        keyboard.release('space')

        prev_score = 0
        state = "PLAYING"

    # maintain 0.1 sec interval
    time.sleep(max(0, 0.1 - (time.time() - start)))