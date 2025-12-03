import time
import json
import threading
import tkinter as tk
from tkinter import messagebox
from pynput import keyboard, mouse
import pyautogui
import os

# ----------------- Глобальные переменные -----------------
recording = False
events = []
start_time = None
stop_playback = False  # для прерывания воспроизведения

# ----------------- Функции управления окном -----------------
def hide_window():
    root.withdraw()

def show_window():
    root.deiconify()

# ----------------- Обработчики мыши -----------------
def on_click(x, y, button, pressed):
    if recording:
        events.append({
            'type': 'mouse',
            'event': 'click',
            'x': x,
            'y': y,
            'button': str(button),
            'pressed': pressed,
            'time': time.time() - start_time
        })

def on_scroll(x, y, dx, dy):
    if recording:
        events.append({
            'type': 'mouse',
            'event': 'scroll',
            'x': x,
            'y': y,
            'dx': dx,
            'dy': dy,
            'time': time.time() - start_time
        })

# ----------------- Обработчики клавиатуры -----------------
def on_press(key):
    global recording, stop_playback
    try:
        if hasattr(key, 'vk'):
            if key.vk == 97:  # NumPad1
                start_recording()
                return
            elif key.vk == 98:  # NumPad2
                stop_recording()
                return
            elif key.vk == 99:  # NumPad3
                stop_playback = True
                print("[INFO] Playback interrupted")
                return
        if recording:
            events.append({
                'type': 'keyboard',
                'event': 'press',
                'key': str(key),
                'time': time.time() - start_time
            })
    except Exception as e:
        print("Error in on_press:", e)

def on_release(key):
    if recording:
        events.append({
            'type': 'keyboard',
            'event': 'release',
            'key': str(key),
            'time': time.time() - start_time
        })

# ----------------- Функции записи -----------------
def start_recording():
    global recording, events, start_time
    if not recording:
        events = []
        start_time = time.time()
        recording = True
        hide_window()
        print("[INFO] Recording started")

def stop_recording():
    global recording
    if recording:
        recording = False
        show_window()
        print("[INFO] Recording stopped")

# ----------------- Сохранение и загрузка -----------------
def save_recording():
    filename = file_entry.get()
    if not filename:
        filename = "recording.json"
    try:
        with open(filename, 'w') as f:
            json.dump(events, f)
        print(f"[INFO] Saved to {filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Cannot save file: {e}")

def load_recording():
    global events
    filename = file_entry.get()
    if not filename:
        filename = "recording.json"
    if not os.path.exists(filename):
        messagebox.showerror("Error", f"File '{filename}' not found")
        return
    try:
        with open(filename, 'r') as f:
            events = json.load(f)
        print(f"[INFO] Loaded from {filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Cannot load file: {e}")

# ----------------- Воспроизведение -----------------
def play_recording():
    global stop_playback
    if not events:
        messagebox.showinfo("Info", "No recording to play")
        return
    hide_window()
    stop_playback = False
    for i, e in enumerate(events):
        if stop_playback:
            print("[INFO] Playback stopped by user")
            break
        delay = e['time'] - events[i-1]['time'] if i > 0 else e['time']
        time.sleep(delay)
        if e['type'] == 'mouse':
            if e['event'] == 'click':
                if e['pressed']:
                    pyautogui.mouseDown(x=e['x'], y=e['y'], button=e['button'].split('.')[-1])
                else:
                    pyautogui.mouseUp(x=e['x'], y=e['y'], button=e['button'].split('.')[-1])
            elif e['event'] == 'scroll':
                pyautogui.scroll(e['dy'], x=e['x'], y=e['y'])
        elif e['type'] == 'keyboard':
            key = e['key'].strip("'")
            if e['event'] == 'press':
                pyautogui.keyDown(key)
            elif e['event'] == 'release':
                pyautogui.keyUp(key)
    show_window()
    print("[INFO] Playback finished or interrupted")

# ----------------- GUI -----------------
root = tk.Tk()
root.title("User Action Recorder")
root.geometry("400x240")

tk.Label(root, text="File name (default: recording.json):").pack(pady=5)
file_entry = tk.Entry(root, width=30)
file_entry.pack(pady=5)

tk.Button(root, text="Save Recording", width=25, command=save_recording).pack(pady=5)
tk.Button(root, text="Load Recording", width=25, command=load_recording).pack(pady=5)
tk.Button(root, text="Play Recording", width=25, command=lambda: threading.Thread(target=play_recording).start()).pack(pady=5)
tk.Label(root, text="Press NumPad1 to start recording\nPress NumPad2 to stop recording\nPress NumPad3 to stop playback").pack(pady=10)

# ----------------- Слушатели -----------------
mouse_listener = mouse.Listener(on_click=on_click, on_scroll=on_scroll)
keyboard_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
mouse_listener.start()
keyboard_listener.start()

root.mainloop()
