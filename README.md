# Stress Monitor

This Python script monitors your keyboard activity system-wide, analyzes your typing speed and error rate, and provides mood/behavior feedback via Windows notifications.

## Features
- Monitors typing speed and errors (backspaces)
- Analyzes mood: Calm, Stressed, Focused
- Sends feedback as Windows notification pop-ups every minute

## Requirements
- Python 3.x
- pynput
- plyer

## Installation
1. Open a terminal in this folder.
2. Install dependencies:
   ```
   pip install pynput plyer
   ```

## Usage
1. Run the script:
   ```
   python stress_monitor.py
   ```
2. The app will run in the background and show notifications every minute based on your typing behavior.

## Notes
- To stop the script, press `Ctrl + C` in the terminal.
- Notifications may not appear if your system blocks them or if you are using a non-Windows OS.

## License
MIT
