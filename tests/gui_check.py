"""
gui_check.py - Opens the real TaskMate window in English and Arabic, then closes it.

This needs a display (it runs on Windows in CI). It does not change tasks.json.
Run from the project folder with:  python tests/gui_check.py
"""

import os
import sys
import tkinter as tk

# Make main.py importable when this script is started from any folder
PROJECT_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_FOLDER)

import main  # noqa: E402


def main_check():
    root = tk.Tk()
    app = main.TaskMateApp(root)   # builds every widget in the current language
    root.update()
    app.change_language("ar")      # rebuilds the window in Arabic
    root.update()
    app.change_language("en")      # and back to English
    root.update()
    root.destroy()
    print("TaskMate window started and rebuilt in English and Arabic.")


if __name__ == "__main__":
    main_check()
