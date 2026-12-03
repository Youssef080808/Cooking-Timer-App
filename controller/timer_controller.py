"""TimerController: connects the Dial & Preset screen to the CookingTimer."""

import math

from model.cooking_timer import (MAX_SECONDS, TimerError, TimerState,
                                 format_friendly, step_size, time_from_parts)
from view.time_up_effect import TimeUpEffect

# The status line under the time, for each state of the timer.
STATUS = {
    TimerState.IDLE: "Set a time with the dial, the boxes or a preset",
    TimerState.READY: "Ready. Press START",
    TimerState.RUNNING: "Counting down. Press STOP to pause",
    TimerState.PAUSED: "Paused. RESUME continues, CANCEL clears the timer",
}
TIME_UP_MESSAGE = "Time's up! Press STOP"


class TimerController:
    """Its only job: the timer.

    It turns what the user does on the Dial & Preset screen (START, STOP,
    presets, dial, boxes, - and +) into calls on the CookingTimer, then
    shows the result on the screen. While the timer runs it checks it
    10 times a second, and starts the "time's up" effect when it ends.
    """

    TICK_MS = 100   # how often the screen is updated while counting down

    def __init__(self, timer, screen, on_time_up=None):
        """timer: the CookingTimer, screen: the DialScreen.
        on_time_up: optional function called when the time runs out
        (the app uses it to bring the Dial screen to the front)."""
        self.timer = timer
        self.screen = screen
        self._on_time_up = on_time_up
        self.effect = TimeUpEffect(screen)
        self._tick_job = None

        screen.connect(start=self.start, stop=self.stop, preset=self.use_preset,
                       step=self.step, dial_changed=self.set_time,
                       boxes_changed=self.set_from_boxes, boxes_done=self.refresh)
        self.refresh()

    def is_counting_down(self):
        """True while the timer is running (its time can't be replaced then)."""
        return self.timer.state is TimerState.RUNNING

    def is_busy(self):
        """True while counting down or while the alarm is going (used before closing)."""
        return self.timer.state is TimerState.RUNNING or self.effect.is_running()

    # ----- Buttons -----

    def start(self):
        try:
            self.timer.start()
        except TimerError as error:
            self.screen.show_status(str(error), "error")
            return
        self._schedule_tick()
        self.refresh()

    def stop(self):
        """The STOP button. What it does depends on the timer:
          * alarm going -> turn it off, back to 00:00:00
          * paused      -> the button says CANCEL: clear the whole timer (00:00:00)
          * running     -> pause (the button then turns into CANCEL)
        """
        if self.effect.is_running():
            self.effect.stop()
            self.timer.set_time(0)
        elif self.timer.state is TimerState.PAUSED:
            self.timer.set_time(0)
        else:
            self.timer.stop()   # pause
            self._cancel_tick()
        self.refresh()

    def use_preset(self, seconds):
        self.set_time(seconds)

    def set_time(self, seconds):
        """A new time from the dial or a preset."""
        self._turn_off_alarm()
        try:
            self.timer.set_time(seconds)
        except TimerError as error:
            self.screen.show_status(str(error), "error")
            return
        self.refresh()

    def set_from_boxes(self, hours, minutes, seconds):
        """The user typed in (or clicked the arrows of) the time boxes."""
        try:
            total = time_from_parts(hours, minutes, seconds)
        except TimerError as error:
            # Input validation: say what is wrong and keep the last good time.
            self.screen.mark_boxes(True)
            self.screen.show_status(str(error), "error")
            return
        self._turn_off_alarm()
        self.timer.set_time(total)
        # Don't rewrite the boxes while the user is still typing in them.
        self.refresh(update_boxes=False)

    def step(self, direction):
        """The - (direction -1) or + (direction +1) button. Also works while running."""
        self._turn_off_alarm()
        change = direction * step_size(self.timer.remaining())
        try:
            self.timer.add_time(change)
        except TimerError as error:
            self.screen.show_status(str(error), "error")
            return
        self.refresh()

    # ----- Counting down -----

    def _schedule_tick(self):
        self._cancel_tick()
        self._tick_job = self.screen.after(self.TICK_MS, self._tick)

    def _cancel_tick(self):
        if self._tick_job is not None:
            self.screen.after_cancel(self._tick_job)
            self._tick_job = None

    def _tick(self):
        self._tick_job = None
        if self.timer.tick():
            self._time_up()
        elif self.timer.state is TimerState.RUNNING:
            self._schedule_tick()
        self.refresh()

    def _time_up(self):
        self.effect.start()
        if self._on_time_up is not None:
            self._on_time_up()

    def _turn_off_alarm(self):
        """Setting a new time also turns the alarm off."""
        if self.effect.is_running():
            self.effect.stop()

    # ----- Showing the timer on the screen -----

    def refresh(self, update_boxes=True):
        """Make the screen match the timer: time, status, and which buttons work."""
        state = self.timer.state
        shown = math.ceil(self.timer.remaining())   # whole seconds, rounded up
        total = self.timer.total
        fraction_left = self.timer.remaining() / total if total else 0.0
        self.screen.show_time(shown, fraction_left, update_boxes)

        alarm = self.effect.is_running()
        if alarm:
            self.screen.show_status(TIME_UP_MESSAGE, "alert")
        else:
            self.screen.show_status(STATUS.get(state, STATUS[TimerState.IDLE]))
        self.screen.mark_boxes(False)

        running = state is TimerState.RUNNING
        paused = state is TimerState.PAUSED
        self.screen.set_controls(
            start_enabled=state in (TimerState.READY, TimerState.PAUSED),
            stop_enabled=running or paused or alarm,
            editing_enabled=not running,
            stop_label="CANCEL" if paused else "STOP",
            start_label="RESUME" if paused else "START",
        )
        # Grey out - or + if pressing it would go below 0 or over 24 hours.
        size = step_size(shown)
        self.screen.set_step_buttons(format_friendly(size),
                                     minus_enabled=shown - size >= 0,
                                     plus_enabled=shown + size <= MAX_SECONDS)
