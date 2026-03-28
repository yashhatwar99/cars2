import torch
import time
import keyboard

from model import model
from screen_capture import get_screen

def take_action(action):
    keyboard.release('left')
    keyboard.release('right')

    if action == 0:
        keyboard.press('left')
    elif action == 1:
        keyboard.press('right')
    # 2 → do nothing

while True:
    start = time.time()

    frame = get_screen()

    flat = frame.flatten()
    tensor = torch.tensor(flat, dtype=torch.float32).unsqueeze(0)

    output = model(tensor)

    action = torch.argmax(output).item()

    take_action(action)

    time.sleep(max(0, 0.1 - (time.time() - start)))