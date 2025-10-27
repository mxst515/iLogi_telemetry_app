import pygame
import sys
import time
from datetime import datetime
import json
import os

os.environ["SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS"] = "1"

try:
    import win32gui
    import win32con
except ImportError:
    print("Błąd: Library pywin32 is not installed. Use 'pip install pywin32'")
    print("Function 'Always on Top' will not work.")
    win32gui = None

WINDOW_WIDTH, WINDOW_HEIGHT = 550, 130

GAS_AXIS = 1
CLUTCH_AXIS = 2
BRAKE_AXIS = 3

GAS_DATA, BRAKE_DATA, CLUTCH_DATA = [], [], []

HISTORY_DURATION_S = 6 # duration of plot on screen
RATE_HZ = 100 #in hz how many data in 1s

INTERVAL_MS = 1000 / RATE_HZ

HISTORY_LEN = int(HISTORY_DURATION_S * RATE_HZ) #prev = 200