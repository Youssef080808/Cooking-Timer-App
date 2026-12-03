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
    # Homebrew's Tkinter package matches the Python version, e.g. python-tk@3.13.
    # (Plain + is used instead of an f-string so this file still gives this
    # message, not a syntax error, on very old Pythons.)
    VERSION = str(sys.version_info[0]) + "." + str(sys.version_info[1])
    sys.exit(
        "Cooking Timer needs Tkinter, which is missing from this Python.\n"
        "How to get it:\n"
        "  Windows: run the Python installer from python.org again, choose\n"
        "           \"Modify\", tick \"tcl/tk and IDLE\", and finish.\n"
        "  macOS:   install Python from python.org (Tkinter is included), or,\n"
        "           if you use Homebrew's Python:  brew install python-tk@" + VERSION + "\n"
        "  Linux:   sudo apt install python3-tk        (Ubuntu, Debian)\n"
        "           sudo dnf install python3-tkinter   (Fedora)\n"
        "Then start the app again with:  python3 main.py  (or  python main.py  on Windows)")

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
