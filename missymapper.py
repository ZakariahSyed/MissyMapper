"""
MissyMapper - map keyboard keys to a virtual Xbox 360 controller (Windows).

Setup:
    pip install vgamepad keyboard
    (vgamepad installs the ViGEmBus driver the first time; accept the prompt)

Run:
    python missymapper.py
"""

import json
import os
import queue
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk

import keyboard
import vgamepad as vg



def resource_path(name):
    """Find a bundled file whether running from source or as a built .exe."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


CONFIG_FILE = os.path.join(os.path.expanduser("~"), ".missymapper.json")
B = vg.XUSB_BUTTON

# (label, kind, target) -- kind is button / trigger / stick
ACTIONS = [
    ("A", "button", B.XUSB_GAMEPAD_A),
    ("B", "button", B.XUSB_GAMEPAD_B),
    ("X", "button", B.XUSB_GAMEPAD_X),
    ("Y", "button", B.XUSB_GAMEPAD_Y),
    ("LB", "button", B.XUSB_GAMEPAD_LEFT_SHOULDER),
    ("RB", "button", B.XUSB_GAMEPAD_RIGHT_SHOULDER),
    ("LT", "trigger", "left"),
    ("RT", "trigger", "right"),
    ("Start", "button", B.XUSB_GAMEPAD_START),
    ("Back", "button", B.XUSB_GAMEPAD_BACK),
    ("L3 (left stick click)", "button", B.XUSB_GAMEPAD_LEFT_THUMB),
    ("R3 (right stick click)", "button", B.XUSB_GAMEPAD_RIGHT_THUMB),
    ("D-pad Up", "button", B.XUSB_GAMEPAD_DPAD_UP),
    ("D-pad Down", "button", B.XUSB_GAMEPAD_DPAD_DOWN),
    ("D-pad Left", "button", B.XUSB_GAMEPAD_DPAD_LEFT),
    ("D-pad Right", "button", B.XUSB_GAMEPAD_DPAD_RIGHT),
    ("Left Stick Up", "stick", ("L", 0, 1)),
    ("Left Stick Down", "stick", ("L", 0, -1)),
    ("Left Stick Left", "stick", ("L", -1, 0)),
    ("Left Stick Right", "stick", ("L", 1, 0)),
    ("Right Stick Up", "stick", ("R", 0, 1)),
    ("Right Stick Down", "stick", ("R", 0, -1)),
    ("Right Stick Left", "stick", ("R", -1, 0)),
    ("Right Stick Right", "stick", ("R", 1, 0)),
]
ACTION_BY_LABEL = {a[0]: a for a in ACTIONS}

DEFAULT_CONFIG = {
    "toggle_key": "f8",
    "mapping": {
        "A": "j", "B": "k", "X": "u", "Y": "i",
        "LB": "q", "RB": "e", "LT": "z", "RT": "c",
        "Start": "enter", "Back": "tab",
        "L3 (left stick click)": "x", "R3 (right stick click)": "v",
        "D-pad Up": "t", "D-pad Down": "g", "D-pad Left": "f", "D-pad Right": "h",
        "Left Stick Up": "w", "Left Stick Down": "s",
        "Left Stick Left": "a", "Left Stick Right": "d",
        "Right Stick Up": "up", "Right Stick Down": "down",
        "Right Stick Left": "left", "Right Stick Right": "right",
    },
}


def load_config():
    try:
        with open(CONFIG_FILE) as f:
            data = json.load(f)
        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["toggle_key"] = data.get("toggle_key", cfg["toggle_key"])
        cfg["mapping"].update(data.get("mapping", {}))
        return cfg
    except (OSError, ValueError):
        return json.loads(json.dumps(DEFAULT_CONFIG))


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(cfg, f, indent=2)
    except OSError:
        pass


class Engine:
    """Reads the keyboard and drives the virtual controller."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.pad = vg.VX360Gamepad()
        self.lock = threading.Lock()
        self.enabled = False
        self.held = set()          # labels of currently held actions
        self.handles = []          # active key hooks
        self.toggle_handle = None
        self.on_toggle = lambda enabled: None

    # ---- controller output ----
    def _apply(self):
        for label, kind, target in ACTIONS:
            if kind == "button":
                (self.pad.press_button if label in self.held
                 else self.pad.release_button)(button=target)
        self.pad.left_trigger(255 if "LT" in self.held else 0)
        self.pad.right_trigger(255 if "RT" in self.held else 0)
        sticks = {"L": [0, 0], "R": [0, 0]}
        for label, kind, target in ACTIONS:
            if kind == "stick" and label in self.held:
                side, dx, dy = target
                sticks[side][0] += dx
                sticks[side][1] += dy
        clamp = lambda v: max(-1.0, min(1.0, float(v)))
        self.pad.left_joystick_float(clamp(sticks["L"][0]), clamp(sticks["L"][1]))
        self.pad.right_joystick_float(clamp(sticks["R"][0]), clamp(sticks["R"][1]))
        self.pad.update()

    def _on_key(self, key, event):
        down = event.event_type == "down"
        with self.lock:
            if not self.enabled:
                return
            for label, k in self.cfg["mapping"].items():
                if k == key:
                    (self.held.add if down else self.held.discard)(label)
            self._apply()

    # ---- on / off ----
    def set_enabled(self, value):
        with self.lock:
            if value == self.enabled:
                return
            self.enabled = value
            if value:
                for key in set(self.cfg["mapping"].values()):
                    if key:
                        h = keyboard.hook_key(
                            key, lambda e, k=key: self._on_key(k, e), suppress=True)
                        self.handles.append(h)
            else:
                for h in self.handles:
                    keyboard.unhook(h)
                self.handles = []
                self.held.clear()
                self.pad.reset()
                self.pad.update()
        self.on_toggle(value)

    def refresh_hooks(self):
        """Re-register hooks after the mapping changes."""
        if self.enabled:
            self.set_enabled(False)
            self.set_enabled(True)

    # ---- toggle hotkey ----
    def register_toggle(self):
        if self.toggle_handle is not None:
            keyboard.unhook(self.toggle_handle)
        state = {"down": False}

        def cb(event):
            if event.event_type == "down":
                if not state["down"]:       # ignore key-repeat
                    state["down"] = True
                    self.set_enabled(not self.enabled)
            else:
                state["down"] = False

        self.toggle_handle = keyboard.hook_key(self.cfg["toggle_key"], cb)


class App:
    def __init__(self):
        self.cfg = load_config()
        self.engine = Engine(self.cfg)
        self.engine.on_toggle = lambda e: self.ui_queue.put(self.update_status)
        self.ui_queue = queue.Queue()

        self.root = tk.Tk()
        self.root.title("MissyMapper")
        try:
            self.root.iconbitmap(resource_path("missy.ico"))
        except Exception:
            pass  # app still works without the icon
        self.root.geometry("380x700")
        self.root.minsize(380, 620)
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

        # --- Logo header: Missy's photo with the MissyMapper wordmark under it ---
        header = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        header.pack(fill="x")
        try:
            self.logo_img = tk.PhotoImage(file=resource_path("missy_logo.png"))
            tk.Label(header, image=self.logo_img).pack()
        except Exception:
            pass  # app still works without the picture
        wordmark = ttk.Frame(header)
        wordmark.pack(pady=(2, 0))
        tk.Label(wordmark, text="Missy", font=("Segoe UI", 24, "bold"),
                 fg="#c9722b").pack(side="left")
        tk.Label(wordmark, text="Mapper", font=("Segoe UI", 24, "bold"),
                 fg="#3a3a3a").pack(side="left")

        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="x")
        self.status = tk.Label(top, text="", font=("Segoe UI", 14, "bold"),
                               fg="white", pady=8)
        self.status.pack(fill="x")
        ttk.Button(top, text="Turn On / Off",
                   command=lambda: self.engine.set_enabled(not self.engine.enabled)
                   ).pack(fill="x", pady=(8, 0))

        row = ttk.Frame(top)
        row.pack(fill="x", pady=(8, 0))
        self.toggle_label = ttk.Label(row, text="")
        self.toggle_label.pack(side="left")
        ttk.Button(row, text="Change on/off key",
                   command=self.change_toggle).pack(side="right")

        self.tree = ttk.Treeview(self.root, columns=("key",), height=16)
        self.tree.heading("#0", text="Xbox control")
        self.tree.heading("key", text="Keyboard key")
        self.tree.column("#0", width=230)
        self.tree.column("key", width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10)
        self.tree.bind("<Double-1>", lambda e: self.rebind())
        for label, *_ in ACTIONS:
            self.tree.insert("", "end", iid=label, text=label)

        bottom = ttk.Frame(self.root, padding=10)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Rebind selected (or double-click)",
                   command=self.rebind).pack(fill="x")
        ttk.Button(bottom, text="Reset to defaults",
                   command=self.reset_defaults).pack(fill="x", pady=(4, 0))
        self.hint = ttk.Label(bottom, text="", foreground="#555")
        self.hint.pack(pady=(6, 0))

        self.refresh_table()
        self.update_status()
        self.engine.register_toggle()
        self.root.after(50, self.pump)

    # ---- UI helpers ----
    def pump(self):
        while not self.ui_queue.empty():
            self.ui_queue.get()()
        self.root.after(50, self.pump)

    def update_status(self):
        on = self.engine.enabled
        self.status.config(text="ON  - keys control the gamepad" if on
                           else "OFF - keyboard works normally",
                           bg="#2e9e4f" if on else "#a33")
        self.toggle_label.config(text=f"On/off key: {self.cfg['toggle_key'].upper()}")

    def refresh_table(self):
        for label, *_ in ACTIONS:
            self.tree.set(label, "key", (self.cfg["mapping"].get(label) or "-").upper())

    def capture_key(self, prompt, callback):
        """Wait for the next key press in a thread, then call callback(key)."""
        self.hint.config(text=prompt)

        def worker():
            while True:
                e = keyboard.read_event(suppress=False)
                if e.event_type == "down":
                    key = e.name.lower()
                    self.ui_queue.put(lambda: (self.hint.config(text=""), callback(key)))
                    return

        threading.Thread(target=worker, daemon=True).start()

    # ---- actions ----
    def change_toggle(self):
        was_on = self.engine.enabled
        self.engine.set_enabled(False)   # so the capture isn't swallowed

        def done(key):
            if key in self.cfg["mapping"].values():
                messagebox.showwarning("Key in use", f"'{key}' is already mapped to a control.")
            else:
                self.cfg["toggle_key"] = key
                save_config(self.cfg)
                self.engine.register_toggle()
            self.update_status()
            if was_on:
                self.engine.set_enabled(True)

        self.capture_key("Press the new on/off key...", done)

    def rebind(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Pick a control", "Select a control in the list first.")
            return
        label = sel[0]
        was_on = self.engine.enabled
        self.engine.set_enabled(False)

        def done(key):
            if key == self.cfg["toggle_key"]:
                messagebox.showwarning("Key in use", "That key is the on/off key.")
            else:
                # free the key if another control already uses it
                for other, k in self.cfg["mapping"].items():
                    if k == key and other != label:
                        self.cfg["mapping"][other] = ""
                self.cfg["mapping"][label] = key
                save_config(self.cfg)
                self.refresh_table()
            if was_on:
                self.engine.set_enabled(True)

        self.capture_key(f"Press a key for: {label}", done)

    def reset_defaults(self):
        was_on = self.engine.enabled
        self.engine.set_enabled(False)
        self.cfg["toggle_key"] = DEFAULT_CONFIG["toggle_key"]
        self.cfg["mapping"] = dict(DEFAULT_CONFIG["mapping"])
        save_config(self.cfg)
        self.engine.register_toggle()
        self.refresh_table()
        self.update_status()
        if was_on:
            self.engine.set_enabled(True)

    def quit(self):
        self.engine.set_enabled(False)
        keyboard.unhook_all()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()
