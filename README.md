# Cooking Timer

A cooking timer with recipes, made with Python 3 and Tkinter for COMP 361, Assignment 4.

Set a time with the dial, the time boxes or a preset, start and stop the timer, and
pick a recipe from your own recipe list to set the timer to its time. You can also
write and save your own recipes. Everything stays on your computer: the app never
connects to the internet.

## What you need

- **Python 3.8 or newer**, with **Tkinter** (Python's built-in window toolkit).
- Nothing else. The app only uses Python's standard library, so there is nothing
  to `pip install`.

## Install and run

First, get the project folder (unzip it, or clone this repository). Then follow
the steps for your computer.

### macOS

1. Install Python from [python.org/downloads](https://www.python.org/downloads/).
   The python.org installer already includes Tkinter.
   - If you use Homebrew's Python instead, add Tkinter with
     `brew install python-tk@3.X`, where `3.X` is your Python version
     (for example `brew install python-tk@3.13`; check it with `python3 --version`).
2. Open **Terminal** and go to the project folder, for example:
   ```
   cd ~/Downloads/Cooking-Timer-App
   ```
3. Start the app:
   ```
   python3 main.py
   ```

### Windows

1. Install Python from [python.org/downloads](https://www.python.org/downloads/).
   In the installer, keep **"tcl/tk and IDLE"** ticked (it is ticked by default);
   that is Tkinter.
   - If Python is already installed but Tkinter is missing, run the installer
     again, choose **Modify**, tick **"tcl/tk and IDLE"** and finish.
2. Open **Command Prompt** and go to the project folder, for example:
   ```
   cd %USERPROFILE%\Downloads\Cooking-Timer-App
   ```
3. Start the app:
   ```
   py main.py
   ```
   (`python main.py` also works if Python was added to your PATH.)

### Linux

1. Install Python and Tkinter with your package manager:
   - Ubuntu / Debian: `sudo apt install python3 python3-tk`
   - Fedora: `sudo dnf install python3 python3-tkinter`
2. Open a terminal, go to the project folder and start the app:
   ```
   cd ~/Downloads/Cooking-Timer-App
   python3 main.py
   ```

### If it doesn't start

- **"Cooking Timer needs Tkinter, which is missing from this Python."**
  Tkinter isn't installed for the Python you used. The message lists what to do
  on each system; it is the same as the steps above.
- **"Cooking Timer needs Python 3.8 or newer."** Install a newer Python from
  python.org.
- You can start the app from any folder, e.g. `python3 path/to/main.py`: it
  always finds its `data` folder next to `main.py`.

## The screens

### Top bar (on every screen)

- **Cooking Timer**: the app's name.
- **☀ Light mode / ☾ Dark mode**: switches between the dark "Deep Space" theme and
  the light "Star Chart" theme. The app remembers your choice next time.
- **About**: a short box about privacy, using the keyboard, and accessibility.

### Dial & Preset screen (the first screen)

This is the timer itself.

- **The dial** looks like a clock: numbers 0 to 55, a gold minute hand and a small
  "planet" that goes round to show the seconds. Whole hours are written inside the
  gold sun in the middle, and a gold arc shows how much time is left.
  - Drag the **gold hand** to set the minutes, or drag the **little planet** to set
    the seconds. Going round past 0 carries on into the next minute or hour, like
    winding a real cooking timer.
  - Or press **Tab** until the dial has a blue ring, then use the arrow keys:
    **Up/Down** = 1 minute, **Right/Left** = 1 second, **Page Up/Page Down** = 1 hour.
- **− and + buttons** change the time by an amount that depends on the time set:

  | Time set | Each press |
  |---|---|
  | under 1 min | 10 s |
  | 1 min to under 5 min | 30 s |
  | 5 min to under 15 min | 1 min |
  | 15 min to under 1 h | 5 min |
  | exactly 1 h | 30 min |
  | over 1 h | 1 h |

  A button is greyed out if pressing it would go below 0 or above 24 hours.
  They also work while the timer is running.
- **The big readout** shows the time as hours:minutes:seconds, and the line under it
  says what the timer is doing, in words.
- **h / min / s boxes**: type a time or use their arrows. If what you type is wrong
  (for example `6x` minutes, or more than 24 hours), the boxes turn red and a message
  says why; the last good time is kept.
- **Presets**: 30 s, 1 min, 5 min, 10 min, 15 min and 60 min set the time in one click.
- **START** starts the timer (it is greyed out until a time is set).
- **STOP** pauses it. While paused, START says **RESUME** (carry on) and STOP says
  **CANCEL** (clear the timer back to 00:00:00).
- While the timer is running, the dial, the boxes and the presets are locked, so the
  time can't be changed by accident (the − and + buttons still work).
- **Time's up:** the sun pulses, gold rings ripple out from it, the background gently
  flashes gold every 2 seconds and the computer's bell rings, until you press **STOP**.
  If you are on another screen, the app comes back to this one. (On some computers the
  bell is very quiet or silent.)
- **Find Recipe** opens the Find Recipe screen.
- Closing the app while the timer is running asks first.

### Find Recipe screen

- **The list** (left) shows the recipes from your recipe file, in the file's order,
  with each recipe's time. It fills in by itself when the app starts.
- **Search**: type part of a name to show only matching recipes (capitals don't matter).
- **Click a recipe** to highlight it. Its name, author, time, ingredients and steps
  appear on the right. You can also use **Up/Down** in the list.
- **Select** sets the timer to the highlighted recipe's time (Enter or a double-click
  does the same). You stay on this screen; press **Go Back** to start the timer.
  - Pressing Select with **no recipe highlighted** opens an error popup; press **OK**
    (or Enter, Space or Escape) to come back to this screen.
  - Select is refused while the timer is counting down; stop or cancel it first.
- **Cancel** clears the highlighted recipe (the timer isn't changed).
- **Go Back** returns to the Dial & Preset screen.
- **Load Recipes** reads the recipe file again. If any recipes in the file are broken,
  the line above the buttons says how many were skipped.
- **+ Add Recipe** opens the Add Recipe screen.

### Add Recipe screen

- Fill in the **Name**, **Author**, **Estimated time** (h / min / s), **Ingredients**
  and **Steps**. Write one ingredient or step per line; blank lines are ignored.
- **Save** checks everything. If something is wrong (an empty box, a time of 0 or over
  24 hours, a name that is already in the list, ...), an error popup says what to fix,
  that box is outlined in red and the cursor is put in it.
- A good recipe is added to the end of your recipe file, and you go back to Find Recipe
  with the new recipe highlighted.
- **Cancel** goes back to Find Recipe. If you typed something, it asks before throwing
  it away.
- Limits: name up to 60 characters, author up to 40, each line up to 200 characters,
  up to 50 ingredients and 50 steps, and a time from 1 second to 24 hours.

### Error popup

A small window with a "!" badge, a message saying what went wrong, and an **OK**
button. While it is open the rest of the app can't be used. OK, Enter, Space or
Escape close it.

## Where your data is kept

- `data/recipes.json`: your recipes (it comes with 9 sample recipes written by
  Claude (AI)). If this file is ever damaged, the app keeps a copy of it as
  `data/recipes.json.bak` before saving anything new.
- `data/settings.json`: your light/dark choice (created the first time you switch).

Nothing else is saved, and nothing is sent anywhere.

## How to test

The tests use Python's built-in `unittest`, so there is nothing to install.

1. Open a terminal and go to the project folder (the one with `main.py`).
2. Run all the tests:
   - macOS / Linux: `python3 -m unittest discover -s tests -v`
   - Windows: `py -m unittest discover -s tests -v`
3. Each test's name is printed with `ok` next to it, and the last line says `OK`
   if they all passed. If any fail, the last line says `FAILED` and lists them.

To run just one file, name it, for example:

```
python3 -m unittest discover -s tests -p tests_timer.py -v
```

What is tested:

- `tests/tests_timer.py`: the timer (setting a time, counting down, pausing, finishing,
  the 24-hour limit) and the time helpers (the − / + step sizes, adding up h/min/s,
  formatting).
- `tests/tests_recipe.py`: checking a recipe is valid, and loading, searching and
  saving the recipe file (including duplicate names, a missing or damaged file, and
  skipped broken recipes).
- `tests/tests_settings.py`: saving and loading the light/dark choice (dark is used if
  the file is missing or damaged).
