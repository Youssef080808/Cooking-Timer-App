"""The clock face on the Dial & Preset screen.

It is drawn like the design picture: a glowing gold sun in the middle,
gold rings around it and a starry sky behind. On top of that are the
things that make it look like a clock: minute numbers, tick marks, a
minute hand and a small "planet" that goes round to show the seconds.

The user can set the time on it:
  * drag the gold hand to set the minutes,
  * drag the little planet to set the seconds
    (going past 0 carries over, like turning a real dial),
  * or, when the dial has the blue focus ring (press Tab to reach it):
    Up/Down = 1 minute, Right/Left = 1 second, Page Up/Page Down = 1 hour.
"""

import math

from model.cooking_timer import MAX_SECONDS
from view.theme import blend
from view.widgets import SpaceBackground


class DialFace(SpaceBackground):
    """The clock face. It shows a time and reports when the user changes it.

    It never changes the timer itself: it calls on_change(new_seconds)
    and the timer controller decides what to do.
    """

    RADIUS = 128         # radius of the clock face, in pixels
    MARGIN = 24          # room around the face for the focus ring and ripples
    GRAB_DISTANCE = 18   # how close to the planet a click must be to grab it
    ORBIT = 0.48         # the seconds planet's orbit, as a part of the radius
    HAND = 0.64          # length of the minute hand, as a part of the radius

    def __init__(self, parent, theme, fonts, on_change):
        size = 2 * (self.RADIUS + self.MARGIN)
        super().__init__(parent, theme, seed=5, width=size, height=size, takefocus=1)
        self.fonts = fonts
        self._on_change = on_change

        # What the face shows
        self._seconds = 0          # time on the face, in whole seconds
        self._fraction_left = 0.0  # 0..1, drawn as the gold arc
        self._editable = True      # False while the timer is running
        self._has_focus = False
        self._sun_extra = 0        # "time's up": how much bigger the sun is
        self._ring_ages = ()       # "time's up": rippling rings (0 = new, 1 = gone)

        # Dragging
        self._drag_unit = None     # 60 when dragging the hand, 1 for the planet
        self._drag_last = 0        # last position (0-59) the mouse was at

        self.configure(cursor="hand2")
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<FocusIn>", lambda event: self._show_focus(True))
        self.bind("<FocusOut>", lambda event: self._show_focus(False))
        keys = {"<Up>": 60, "<Down>": -60, "<Right>": 1, "<Left>": -1,
                "<Prior>": 3600, "<Next>": -3600}   # Prior/Next = Page Up/Down
        for key, change in keys.items():
            self.bind(key, lambda event, change=change: self._nudge(change))

    # ----- Things the screen calls -----

    def show(self, seconds, fraction_left):
        """Show a time (whole seconds) and how much of it is left (0 to 1)."""
        self._seconds = seconds
        self._fraction_left = fraction_left
        self.redraw()

    def set_editable(self, editable):
        """Allow or block changing the time (it is blocked while running)."""
        self._editable = editable
        self.configure(cursor="hand2" if editable else "arrow",
                       takefocus=1 if editable else 0)
        self.redraw()

    def set_supernova(self, sun_extra, ring_ages):
        """Draw the "time's up" supernova: a bigger sun and rippling rings."""
        self._sun_extra = sun_extra
        self._ring_ages = tuple(ring_ages)
        self.redraw()

    # ----- Drawing -----

    def draw_content(self, width, height):
        t = self.theme
        cx, cy, R = width / 2, height / 2, self.RADIUS
        hours, rest = divmod(self._seconds, 3600)
        minutes, secs = divmod(rest, 60)
        face = blend(t.background, t.surface, 0.85)
        tag = "content"

        if self._has_focus and self._editable:
            ring = R + 10
            self.create_oval(cx - ring, cy - ring, cx + ring, cy + ring,
                             outline=t.focus, width=3, tags=tag)

        # The face, with the soft glow of the sun.
        self.create_oval(cx - R, cy - R, cx + R, cy + R, fill=face, outline="", tags=tag)
        glow = R * 0.55
        for i in range(16):
            r = glow * (1 - i / 16)
            self.create_oval(cx - r, cy - r, cx + r, cy + r, outline="", tags=tag,
                             fill=blend(face, t.gold, 0.42 * ((i + 1) / 16) ** 1.8))
        self.create_oval(cx - R, cy - R, cx + R, cy + R, outline=t.gold_ring, width=3, tags=tag)

        # Tick marks: a long one every 5 minutes, a short one for each minute.
        for minute in range(60):
            major = minute % 5 == 0
            x1, y1 = _point(cx, cy, R - (16 if major else 10), minute)
            x2, y2 = _point(cx, cy, R - 5, minute)
            self.create_line(x1, y1, x2, y2, width=2 if major else 1, tags=tag,
                             fill=t.gold_ring if major else blend(face, t.gold_ring, 0.55))

        # Numbers 0 to 55. 0, 15, 30 and 45 are bigger, like the wireframe.
        for minute in range(0, 60, 5):
            x, y = _point(cx, cy, R - 31, minute)
            big = minute % 15 == 0
            self.create_text(x, y, text=str(minute), tags=tag,
                             font=self.fonts.button if big else self.fonts.small,
                             fill=t.accent_text if big else t.text_muted)

        # Inner ring, and the dashed "orbit" the seconds planet travels on.
        inner, orbit = R * 0.68, R * self.ORBIT
        self.create_oval(cx - inner, cy - inner, cx + inner, cy + inner,
                         outline=t.gold_soft, width=2, tags=tag)
        self.create_oval(cx - orbit, cy - orbit, cx + orbit, cy + orbit,
                         outline=t.gold_ring, dash=(4, 6), width=2, tags=tag)
        # Time left, as a gold arc that shrinks clockwise from the top.
        if self._fraction_left > 0:
            self.create_arc(cx - orbit, cy - orbit, cx + orbit, cy + orbit, start=90,
                            extent=-min(359.9, 360 * self._fraction_left), style="arc",
                            outline=t.dial_hand, width=5, tags=tag)

        # "Time's up": rings ripple out from the sun and fade away.
        for age in self._ring_ages:
            r = 25 + (R + self.MARGIN - 27) * age
            # Fade into whatever is behind the ring: the face, the sky or the flash.
            behind = face if r <= R else (self._flash or t.background)
            self.create_oval(cx - r, cy - r, cx + r, cy + r, width=3, tags=tag,
                             outline=blend(t.gold_ring, behind, age))

        # The minute hand (with a round knob to grab when the time can be changed).
        hx, hy = _point(cx, cy, R * self.HAND, minutes + secs / 60)
        self.create_line(cx, cy, hx, hy, fill=t.dial_hand, width=6, capstyle="round", tags=tag)
        if self._editable:
            self.create_oval(hx - 9, hy - 9, hx + 9, hy + 9, fill=t.dial_hand,
                             outline=t.text, width=2, tags=tag)

        # The seconds planet.
        px, py = _point(cx, cy, orbit, secs)
        if self._editable:
            self.create_oval(px - 11, py - 11, px + 11, py + 11, outline=t.text, width=2, tags=tag)
        self.create_oval(px - 7, py - 7, px + 7, py + 7, fill=t.star,
                         outline=t.gold_ring, tags=tag)

        # The sun in the middle. Whole hours are written inside it.
        s = 25 + self._sun_extra
        self.create_oval(cx - s, cy - s, cx + s, cy + s, fill=t.gold, width=2, tags=tag,
                         outline=blend(t.gold, "#FFFFFF", 0.35))
        if hours:
            self.create_text(cx, cy, text=f"{hours} h", font=self.fonts.small + ("bold",),
                             fill=t.on_gold, tags=tag)

    # ----- Mouse -----

    def _on_press(self, event):
        if not self._editable:
            return
        cx, cy = self.winfo_width() / 2, self.winfo_height() / 2
        orbit = self.RADIUS * self.ORBIT
        px, py = _point(cx, cy, orbit, self._seconds % 60)
        if math.hypot(event.x - px, event.y - py) <= self.GRAB_DISTANCE:
            self._drag_unit = 1                       # the planet: seconds
            self._drag_last = self._seconds % 60
        elif math.hypot(event.x - cx, event.y - cy) <= self.RADIUS + 8:
            self._drag_unit = 60                      # anywhere else on the face: minutes
            self._drag_last = (self._seconds // 60) % 60
        else:
            return                                    # outside the face
        self._on_drag(event)   # the hand jumps to where the user clicked

    def _on_drag(self, event):
        if self._drag_unit is None or not self._editable:
            return
        cx, cy = self.winfo_width() / 2, self.winfo_height() / 2
        position = _position_at(event.x - cx, event.y - cy)
        # How far the mouse moved round the dial, going the short way round.
        # Passing 0 this way carries over (59 -> 0 adds a minute or an hour).
        moved = (position - self._drag_last + 30) % 60 - 30
        self._drag_last = position
        if moved:
            self._change(moved * self._drag_unit)

    def _on_release(self, event):
        self._drag_unit = None

    # ----- Keyboard -----

    def _nudge(self, change):
        if self._editable:
            self._change(change)

    def _show_focus(self, has_focus):
        self._has_focus = has_focus
        self.redraw()

    def _change(self, change):
        """Tell the controller the new time, kept between 0 and 24 hours."""
        new_seconds = min(MAX_SECONDS, max(0, self._seconds + change))
        if new_seconds != self._seconds:
            self._on_change(new_seconds)


def _point(cx, cy, radius, position):
    """The (x, y) of a position 0-60 on the face (0 at the top, going clockwise)."""
    angle = math.radians(position * 6)
    return cx + radius * math.sin(angle), cy - radius * math.cos(angle)


def _position_at(dx, dy):
    """The nearest whole position 0-59 to a point (dx, dy) from the centre."""
    angle = math.degrees(math.atan2(dx, -dy)) % 360
    return round(angle / 6) % 60
