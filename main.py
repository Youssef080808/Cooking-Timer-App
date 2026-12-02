"""Cooking Timer: start the app from here.

Run it with:   python main.py
It needs Python 3.8 or newer and uses only the standard library,
so nothing has to be installed.
"""

import os
import sys

# Check the basics first, so the user gets a clear message instead of a crash.
if sys.version_info < (3, 8):
    sys.exit("Cooking Timer needs Python 3.8 or newer.")

try:
    import tkinter  # noqa: F401  (only checking that it is installed)
except ImportError:
    sys.exit("Cooking Timer needs Tkinter, which is missing from this Python.\n"
             "On Linux, install it with:  sudo apt install python3-tk")

from controller.app_controller import AppController

# The data folder sits next to this file, so the app finds its recipes
# no matter which folder it is started from.
APP_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(APP_FOLDER, "data")


def main():
    app = AppController(DATA_FOLDER)
    app.run()


if __name__ == "__main__":
    main()
