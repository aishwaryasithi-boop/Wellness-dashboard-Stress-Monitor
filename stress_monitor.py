# Stress Monitor - Keyboard Activity & Mood Feedback
# Monitors typing speed and errors, analyzes mood, and shows Windows notifications

import time
from pynput import keyboard
from plyer import notification
import threading
import random

TYPING_INTERVAL = 60  # seconds (1 minute)
ERROR_KEY = keyboard.Key.backspace

MOTIVATIONAL_QUOTES = [
    "You’re doing amazing work!",
    "Great job staying focused!",
    "Your error rate is improving!",
    "Keep up the great effort!",
    "Every keystroke is progress!"
]

class TypingMonitor:
    def __init__(self):
        self.char_count = 0
        self.error_count = 0
        self.start_time = time.time()
        self.last_notify = time.time()
        self.focus_score = 100

    def on_press(self, key):
        now = time.time()
        if hasattr(key, 'char') and key.char is not None:
            self.char_count += 1
        elif key == ERROR_KEY:
            self.error_count += 1
        if now - self.last_notify > TYPING_INTERVAL:
            self.analyze_and_notify()
            self.reset()
            self.last_notify = now

    def analyze_and_notify(self):
        elapsed_min = (time.time() - self.start_time) / 60
        speed = self.char_count / elapsed_min if elapsed_min else 0
        error_rate = (self.error_count / self.char_count * 100) if self.char_count else 0
        # Focus score logic
        if error_rate > 10:
            self.focus_score -= 5
        elif error_rate > 5:
            self.focus_score -= 2
        if speed < 100:
            self.focus_score -= 2
        elif speed > 200 and error_rate < 5:
            self.focus_score += 2
        self.focus_score = max(0, min(100, self.focus_score))
        # Feedback
        if speed < 100:
            feedback = 'You seem relaxed or distracted.'
        elif error_rate > 10:
            feedback = 'You might be stressed or frustrated.'
        else:
            feedback = 'You are focused and typing efficiently!'
        quote = random.choice(MOTIVATIONAL_QUOTES)
        notification.notify(
            title=f'Focus Score: {self.focus_score}/100',
            message=f'Typing Speed: {speed:.2f} chars/min\nError Rate: {error_rate:.2f}%\n{feedback}\n{quote}',
            timeout=10
        )

    def reset(self):
        self.char_count = 0
        self.error_count = 0
        self.start_time = time.time()

if __name__ == '__main__':
    monitor = TypingMonitor()
    with keyboard.Listener(on_press=monitor.on_press) as listener:
        listener.join()