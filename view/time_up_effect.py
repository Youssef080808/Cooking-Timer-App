"""What happens when the timer reaches zero: a "supernova" with a slow flash.

  * The sun in the middle of the dial pulses and gold rings ripple out
    from it, like the orbits in the design picture.
  * The background gently fades to gold and back once every 2 seconds.
    That is far below the 3-flashes-a-second limit that can trigger
    seizures, and the soft fade is easier on the eyes than a hard blink.
  * The computer's bell rings at the start of each flash.
  * "Time's up! Press STOP" is shown in words; during the flash it
    switches to a colour that stays easy to read.
It keeps going until stop() is called (when the user presses STOP).
"""

import math
import time

from view.theme import blend


class TimeUpEffect:
    """Plays the "time's up" animation on the Dial & Preset screen."""

    FRAME_MS = 80          # time between animation frames (about 12 a second)
    FLASH_EVERY = 2.0      # seconds from one flash to the next
    FLASH_STRENGTH = 0.45  # how gold the background gets (0 = none, 1 = full gold)
    RING_EVERY = 0.8       # a new ring starts every 0.8 s ...
    RING_LIFE = 2.4        # ... and takes 2.4 s to ripple out and fade away
    SUN_PULSE = 7          # how many pixels the sun grows and shrinks

    def __init__(self, screen):
        self._screen = screen   # the DialScreen it draws on
        self._job = None        # the next scheduled frame
        self._started = 0.0
        self._last_flash = -1   # which flash we are on (to ring the bell once each)

    def is_running(self):
        return self._job is not None

    def start(self):
        if self.is_running():
            return
        self._started = time.monotonic()
        self._last_flash = -1
        self._next_frame()

    def stop(self):
        if self._job is not None:
            self._screen.after_cancel(self._job)
            self._job = None
        self._screen.show_time_up_frame(None)   # back to normal

    def _next_frame(self):
        seconds = time.monotonic() - self._started

        flash_number = int(seconds // self.FLASH_EVERY)
        if flash_number != self._last_flash:
            self._last_flash = flash_number
            self._screen.bell()

        theme = self._screen.theme
        amount = self._flash_amount(seconds % self.FLASH_EVERY)
        flash_color = blend(theme.background, theme.gold, self.FLASH_STRENGTH * amount) if amount else None
        sun_extra = self.SUN_PULSE * math.sin(2 * math.pi * seconds / self.RING_EVERY)
        ring_ages = [((seconds + i * self.RING_EVERY) % self.RING_LIFE) / self.RING_LIFE
                     for i in range(round(self.RING_LIFE / self.RING_EVERY))]
        self._screen.show_time_up_frame(flash_color, sun_extra, ring_ages,
                                        message_on_flash=amount > 0.5)
        self._job = self._screen.after(self.FRAME_MS, self._next_frame)

    @staticmethod
    def _flash_amount(t):
        """How strong the flash is, `t` seconds into each 2-second cycle (0 to 1).

        Fades in for 0.25 s, stays for 0.6 s, fades out for 0.25 s, then
        stays off until the next flash.
        """
        if t < 0.25:
            return t / 0.25
        if t < 0.85:
            return 1.0
        if t < 1.10:
            return 1 - (t - 0.85) / 0.25
        return 0.0
