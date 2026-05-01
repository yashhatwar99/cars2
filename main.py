import cv2
import numpy as np
import mss
import torch
import torch.nn as nn
import torch.nn.functional as F
import time
import pyautogui
import random
import pickle
import os


epsilon = 0.3
episode_count = 0


fuel_cooldown = False
fuel_time = 0
fuel_pick_times = []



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
        return x

model = SimpleNN()
top_episodes = []
current_episode = []

if os.path.exists("model.pth"):
    model.load_state_dict(torch.load("model.pth"))
    print("Model loaded")

if os.path.exists("data.pkl"):
    with open("data.pkl", "rb") as f:
        top_episodes = pickle.load(f)
    print("Training data loaded")

optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
loss_fn = nn.CrossEntropyLoss()

# -----------------------------
# MEMORY
# -----------------------------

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

def is_fuel_green(color):
    r, g, b = color
    return (g > 200 and r < 80 and b < 80)

def detect_fuel_pick(frame, current_time):
    global fuel_cooldown, fuel_time, fuel_pick_times

    x, y = 246, 27
    color = get_pixel_color(frame, x, y)

    if not fuel_cooldown and is_fuel_green(color):
        fuel_pick_times.append(current_time)
        fuel_cooldown = True
        fuel_time = current_time

        print("Fuel picked!")

        return True

    if fuel_cooldown and (current_time - fuel_time > 3):
        fuel_cooldown = False

    return False




def get_death_region(frame):
    return frame[45:130, 700:1060]

def detect_death_simple(region):
    gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)

    edges = cv2.Canny(gray, 50, 150)

    score = np.sum(edges)

    print("Edge Score:", score)  # debug

    if score > 1000000:
        return "DOWN"
    else:
        return "FUEL"

def get_screen():
    img = np.array(sct.grab(monitor))
    img = img[:, :, :3]

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (84, 84))
    normalized = resized / 255.0

    return normalized, img

def get_raw_screen():
    img = np.array(sct.grab(monitor))
    img = np.ascontiguousarray(img[:, :, :3])
    return img

# -----------------------------
# PIXEL COLOR
# -----------------------------
def get_pixel_color(frame, x, y):
    b, g, r = frame[y, x]
    return (r, g, b)

# -----------------------------
# CONFIG
# -----------------------------
X, Y = 31, 31

COLOR_PLAYING = (200, 0, 8)
COLOR_GAME_OVER = (51, 70, 77)
COLOR_MENU = (255, 203, 21)

CLICK_GAME_OVER = (859, 511)
CLICK_MENU = (974, 492)

def is_close(c1, c2, tol=40):
    return all(abs(a - b) < tol for a, b in zip(c1, c2))

def detect_state(frame):
    color = get_pixel_color(frame, X, Y)

    if is_close(color, COLOR_PLAYING):
        return "PLAYING"
    elif is_close(color, COLOR_GAME_OVER):
        return "GAME_OVER"
    elif is_close(color, COLOR_MENU):
        return "MENU"
    else:
        return "UNKNOWN"

# -----------------------------
# ACTION
# -----------------------------
def take_action(action):
    pyautogui.mouseUp()

    brake = (134 + monitor["left"], 540 + monitor["top"])
    accel = (1072 + monitor["left"], 538 + monitor["top"])

    if action == 0:
        pyautogui.mouseDown(brake[0], brake[1])
    elif action == 1:
        pyautogui.mouseDown(accel[0], accel[1])

# -----------------------------
# TRAINING
# -----------------------------
def train_model():
    # for episode in top_episodes:
    max_score = max(e["score"] for e in top_episodes)

    for episode in top_episodes:
        weight = episode["score"] / max_score
        for state, action in episode["data"]:

            state = torch.tensor(state, dtype=torch.float32).unsqueeze(0)
            target = torch.tensor([action])

            output = model(state)

            loss = loss_fn(output, target) * weight
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

def save_all():
    torch.save(model.state_dict(), "model.pth")

    with open("data.pkl", "wb") as f:
        pickle.dump(top_episodes, f)

    print("Saved model + data")
# -----------------------------
# MAIN LOOP
# -----------------------------
episode_start_time = time.time()
game_over_time = None
episode_active = True
death_detected = False

while True:
    start = time.time()

    raw_frame = get_raw_screen()
    state = detect_state(raw_frame)

    # DEBUG (optional)
    cv2.circle(raw_frame, CLICK_GAME_OVER, 10, (0,0,255), 2)
    cv2.circle(raw_frame, CLICK_MENU, 10, (0,255,0), 2)
    cv2.imshow("Debug", raw_frame)

    # ---------------- PLAYING ----------------
    if state == "PLAYING":

        if not episode_active:
            death_detected = False
            fuel_pick_times.clear()   # 🔥 reset
            episode_start_time = time.time()
            episode_active = True

        processed_frame, _ = get_screen()
        flat = (processed_frame * 255).astype(np.uint8).flatten()
        # 20% random
        if random.random() < epsilon:
            action = random.choices([0,1,2], weights=[2,5,1])[0]
        else:
            tensor = torch.tensor(flat, dtype=torch.float32).unsqueeze(0) / 255.0
            output = model(tensor)
            action = torch.argmax(output).item()
        current_time = time.time() - episode_start_time
        fuel_picked = detect_fuel_pick(raw_frame, current_time)
        take_action(action)
        current_episode.append((flat, action))

    # ---------------- GAME OVER ----------------
    elif state == "GAME_OVER":

        pyautogui.mouseUp()

        if episode_active:
            # save ONCE
            prev_fuel_times = fuel_pick_times.copy()
            episode_score = time.time() - episode_start_time
            print(f"Score: {episode_score:.2f}s | Epsilon: {epsilon:.3f}")

            top_episodes.append({
                "score": episode_score,
                "data": current_episode
            })

            top_episodes[:] = sorted(
                top_episodes, key=lambda x: x["score"], reverse=True
            )[:5]

            # train_model()

            episode_count += 1

            if episode_count % 2 == 0:
                for _ in range(3):
                    train_model()


            save_all()
            epsilon = max(0.1, epsilon * 0.997)

            current_episode = []
            episode_active = False

            game_over_time = time.time()

        # wait 3 sec then click repeatedly
        if game_over_time and (time.time() - game_over_time > 3) and not death_detected:
            death_detected = True

            # 🔥 Detect death ONLY ONCE here
            death_region = get_death_region(raw_frame)
            death_type = detect_death_simple(death_region)

            print("Final Death Type:", death_type)

            # Optional debug
            # cv2.imshow("Death Region", death_region)

            # click to continue
            for _ in range(3):
                pyautogui.click(
                    CLICK_GAME_OVER[0] + monitor["left"],
                    CLICK_GAME_OVER[1] + monitor["top"]
                )
                time.sleep(0.2)

            game_over_time = None

    # ---------------- MENU ----------------
    elif state == "MENU":
        time.sleep(1)  # small delay

        for _ in range(3):  # click multiple times (safe)
            pyautogui.click(
                CLICK_MENU[0] + monitor["left"],
                CLICK_MENU[1] + monitor["top"]
            )
            time.sleep(0.2)

    # ---------------- UNKNOWN ----------------
    else:
        pass

    if cv2.waitKey(1) & 0xFF == ord('q'):
        save_all()
        pyautogui.mouseUp()
        break

    time.sleep(0.1)

cv2.destroyAllWindows()