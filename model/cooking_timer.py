"""The countdown timer behind the Dial & Preset screen.

This module knows nothing about Tkinter. The timer controller tells it
what to do (set, start, stop) and calls tick() a few times a second to
find out when the time is up.
"""

import math
import time
from enum import Enum

# The longest time the timer (and a recipe) can be set to: 24 hours.
MAX_SECONDS = 24 * 60 * 60


class TimerError(ValueError):
    """Raised when the timer is asked to do something it can't do.

    The message is written for the user, so the controller can show it
    in a popup as it is.
    """


class TimerState(Enum):
    """The states the timer can be in."""

    IDLE = "idle"          # no time set (00:00:00)
    READY = "ready"        # a time is set but the timer hasn't started
    RUNNING = "running"    # counting down
    PAUSED = "paused"      # Stop was pressed; Start continues from here
    FINISHED = "finished"  # the countdown reached zero


class CookingTimer:
    """Counts down from a set number of seconds.

    Instead of subtracting one second at a time, the timer remembers the
    moment it should end. That keeps it accurate even if the screen is
    slow to update.
    """

    def __init__(self, clock=time.monotonic):
        # `clock` is a function that returns "now" in seconds. The app uses
        # time.monotonic, which never jumps when the computer's clock is
        # changed. A test can pass in a fake clock instead.
        self._clock = clock
        self._total = 0          # the time that was set, in seconds
        self._remaining = 0.0    # time left (kept up to date while not running)
        self._end_time = None    # when the countdown hits zero (only while running)
        self._state = TimerState.IDLE

    # ----- Reading the timer -----

    @property
    def state(self):
        """The current TimerState."""
        return self._state

    @property
    def total(self):
        """The time that was set, in seconds (used to draw progress)."""
        return self._total

    def remaining(self):
        """Seconds left, as a decimal number. Never below 0."""
        if self._state is TimerState.RUNNING:
            return max(0.0, self._end_time - self._clock())
        return self._remaining

    # ----- Changing the timer -----

    def set_time(self, seconds):
        """Set the countdown to `seconds` (0 up to 24 hours).

        Not allowed while the timer is running, because the dial and the
        presets are locked until the user presses Stop.
        """
        if self._state is TimerState.RUNNING:
            raise TimerError("Press Stop before changing the time.")
        seconds = check_seconds(seconds, allow_zero=True)
        self._total = seconds
        self._remaining = float(seconds)
        self._end_time = None
        self._state = TimerState.READY if seconds > 0 else TimerState.IDLE

    def start(self):
        """Start counting down, or continue after Stop."""
        if self._state is TimerState.RUNNING:
            return  # already running: pressing Start again does nothing
        if self._remaining <= 0:
            raise TimerError("Set a time first, with the dial or a preset.")
        self._end_time = self._clock() + self._remaining
        self._state = TimerState.RUNNING

    def stop(self):
        """Pause the countdown. Pressing Start continues from here."""
        if self._state is not TimerState.RUNNING:
            return  # nothing is running, so there is nothing to pause
        time_left = self.remaining()
        if time_left <= 0:
            return  # time is already up; let tick() report it
        self._remaining = time_left
        self._end_time = None
        self._state = TimerState.PAUSED

    def add_time(self, seconds):
        """Add time, or take it away with a negative number (the - and + buttons).

        Unlike set_time(), this also works while the timer is running.
        Raises TimerError if the time shown would go below 0 or above
        24 hours.
        """
        if isinstance(seconds, bool) or not isinstance(seconds, int):
            raise TimerError("The change must be a whole number of seconds.")
        shown = math.ceil(self.remaining())   # the whole seconds on the readout
        new_time = shown + seconds
        if new_time < 0:
            raise TimerError("The time can't go below 0.")
        if new_time > MAX_SECONDS:
            raise TimerError("The time can't be more than 24 hours.")

        if self._state is TimerState.RUNNING:
            self._end_time += seconds
            # Keep the total at least as big as the time left, so the
            # progress arc never shows more than a full circle.
            self._total = max(self._total + seconds, new_time)
        elif self._state is TimerState.PAUSED:
            self._remaining = max(0.0, self._remaining + seconds)
            self._total = max(self._total + seconds, new_time)
            if self._remaining <= 0:
                self.set_time(0)
        else:
            # Not started (or finished): this is just setting a new time.
            self.set_time(new_time)

    def tick(self):
        """Check whether the time has just run out.

        The controller calls this a few times a second. It returns True
        only once, at the moment the timer reaches zero, so the
        "time's up" effect plays only once.
        """
        if self._state is TimerState.RUNNING and self.remaining() <= 0:
            self._remaining = 0.0
            self._end_time = None
            self._state = TimerState.FINISHED
            return True
        return False


# ----- Helper functions (used by the timer, recipes and screens) -----

def check_seconds(seconds, allow_zero=False):
    """Make sure `seconds` is a whole number within the 24-hour limit.

    Returns the number unchanged, or raises TimerError with a message
    the user can read.
    """
    # In Python, True and False count as the numbers 1 and 0, so rule them out.
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TimerError("The time must be a whole number of seconds.")
    if seconds < 0:
        raise TimerError("The time can't be negative.")
    if seconds == 0 and not allow_zero:
        raise TimerError("The time must be at least 1 second.")
    if seconds > MAX_SECONDS:
        raise TimerError("The time can't be more than 24 hours.")
    return seconds


def step_size(seconds):
    """How much one press of the - or + button changes the time.

    The step grows with the time, so each press is a sensible amount:
        1 h or more          -> 1 h   (but exactly 1 h -> 30 min, so - doesn't jump to 0)
        15 min up to 1 h     -> 5 min
        5 min up to 15 min   -> 1 min
        1 min up to 5 min    -> 30 s
        under 1 min          -> 10 s
    """
    seconds = math.ceil(seconds)
    if seconds == 3600:
        return 30 * 60
    if seconds >= 3600:
        return 3600
    if seconds >= 15 * 60:
        return 5 * 60
    if seconds >= 5 * 60:
        return 60
    if seconds >= 60:
        return 30
    return 10


def time_from_parts(hours, minutes, seconds):
    """Turn hours, minutes and seconds into a total number of seconds.

    Each part can be a number or the text typed in a box. Empty boxes
    count as 0. Raises TimerError if a part isn't a whole number, is out
    of range, or the total is more than 24 hours.
    """
    h = _read_part(hours, "Hours", 24)
    m = _read_part(minutes, "Minutes", 59)
    s = _read_part(seconds, "Seconds", 59)
    total = h * 3600 + m * 60 + s
    if total > MAX_SECONDS:
        raise TimerError("The time can't be more than 24 hours.")
    return total


def _read_part(value, label, highest):
    """Read one part of a time (for example the Minutes box)."""
    message = f"{label} must be a whole number from 0 to {highest}."
    if isinstance(value, str):
        text = value.strip()
        if text == "":
            return 0  # an empty box means 0
        # Only the digits 0-9 are allowed: no minus sign, no decimal point.
        if not (text.isascii() and text.isdigit()):
            raise TimerError(message)
        value = int(text)
    elif isinstance(value, bool) or not isinstance(value, int):
        raise TimerError(message)
    if not 0 <= value <= highest:
        raise TimerError(message)
    return value


def format_clock(seconds):
    """Show a time as HH:MM:SS for the digital readout, e.g. 00:06:30.

    Part-seconds are rounded up, so the readout only shows 00:00:00
    when the time is really up.
    """
    whole = max(0, math.ceil(seconds))
    hours, rest = divmod(whole, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_friendly(seconds):
    """Show a time in words for the recipe list, e.g. "1 h 5 min" or "30 s"."""
    hours, rest = divmod(int(seconds), 3600)
    minutes, secs = divmod(rest, 60)
    parts = []
    if hours:
        parts.append(f"{hours} h")
    if minutes:
        parts.append(f"{minutes} min")
    if secs or not parts:
        parts.append(f"{secs} s")
    return " ".join(parts)
