"""Reusable widgets: the rounded button and the starry space background."""

import math
import random
import tkinter as tk
import tkinter.font as tkfont

from view.theme import blend


def rounded_rect_points(x1, y1, x2, y2, radius, steps=8):
    """The corner points of a rectangle with round corners.

    Each corner is a quarter circle made of `steps` short lines. The
    result can be drawn with Canvas.create_polygon.
    """
    r = max(0, min(radius, (x2 - x1) / 2, (y2 - y1) / 2))
    # Centre of each corner's quarter circle, and the angle it starts at
    # (going clockwise from the top-right corner).
    corners = [(x2 - r, y1 + r, 270), (x2 - r, y2 - r, 0),
               (x1 + r, y2 - r, 90), (x1 + r, y1 + r, 180)]
    points = []
    for cx, cy, start in corners:
        for i in range(steps + 1):
            angle = math.radians(start + 90 * i / steps)
            points.append(cx + r * math.cos(angle))
            points.append(cy + r * math.sin(angle))
    return points


class RoundedButton(tk.Canvas):
    """A large button with round corners.

    Normal Tkinter buttons can't have round corners, so this one is
    drawn on a Canvas. It still behaves like a normal button:
      * click it with the mouse, or
      * press Tab until it has the focus ring, then press Enter or Space.
    A button can be turned off with set_enabled(False); it then turns
    grey, ignores clicks and is skipped by Tab.

    Styles:
      "primary"   - filled gold, for the main action (Start)
      "secondary" - outlined, for every other button
      "small"     - a smaller outlined button for the top bar
    """

    RADIUS = 18          # how round the corners are, in pixels
    RING_GAP = 4         # room around the button for the focus ring
    MIN_HEIGHT = 48      # normal buttons are at least this tall (easy to press)
    SMALL_HEIGHT = 34    # the small top-bar buttons
    PAD_X = 24           # space between the text and the button's sides
    PAD_Y = 10

    def __init__(self, parent, text, command, theme, fonts, style="secondary",
                 width=None, height=None, surface="background"):
        """Create the button.

        text     - the label; use "\\n" for two lines (e.g. "Find\\nRecipe")
        command  - the function to call when the button is pressed
        theme    - the current Theme
        fonts    - the app's Fonts
        style    - "primary", "secondary" or "small"
        width, height - size in pixels; worked out from the text if left out.
                   The button also grows if its layout gives it more room.
        surface  - which theme colour is behind the button
                   ("background" or "surface"), so the corners blend in
        """
        self._text = text
        self._command = command
        self._theme = theme
        self._style = style
        self._surface = surface
        self._font = fonts.small if style == "small" else fonts.button

        # What the button looks like right now
        self._enabled = True
        self._hover = False
        self._pressed = False
        self._has_focus = False

        width, height = self._natural_size(width, height)
        super().__init__(parent, width=width, height=height,
                         bg=getattr(theme, surface), highlightthickness=0,
                         bd=0, takefocus=1, cursor="hand2")

        # Mouse
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        # Keyboard
        self.bind("<FocusIn>", lambda event: self._show_focus(True))
        self.bind("<FocusOut>", lambda event: self._show_focus(False))
        for key in ("<Return>", "<KP_Enter>", "<space>"):
            self.bind(key, self._on_key)
        # Redraw whenever the button changes size
        self.bind("<Configure>", lambda event: self._redraw())

        self._redraw()

    # ----- Things the rest of the app can call -----

    def invoke(self):
        """Press the button (does nothing if it is turned off)."""
        if self._enabled and self._command is not None:
            self._command()

    def set_enabled(self, enabled):
        """Turn the button on or off."""
        self._enabled = enabled
        if not enabled:
            self._hover = False
            self._pressed = False
        self.configure(takefocus=1 if enabled else 0,
                       cursor="hand2" if enabled else "arrow")
        self._redraw()

    def is_enabled(self):
        return self._enabled

    def set_text(self, text):
        """Change the label (the button keeps its size)."""
        self._text = text
        self._redraw()

    def set_theme(self, theme):
        """Redraw the button in another theme (light or dark)."""
        self._theme = theme
        self.configure(bg=getattr(theme, self._surface))
        self._redraw()

    # ----- Drawing -----

    def _natural_size(self, width, height):
        """Work out a size that fits the text, unless one was given."""
        font = tkfont.Font(font=self._font)
        lines = self._text.split("\n")
        text_width = max(font.measure(line) for line in lines)
        text_height = font.metrics("linespace") * len(lines)
        gap = 2 * self.RING_GAP
        if self._style == "small":
            min_height = self.SMALL_HEIGHT
            pad_x = self.PAD_X // 2
        else:
            min_height = self.MIN_HEIGHT
            pad_x = self.PAD_X
        if width is None:
            width = text_width + 2 * pad_x + gap
        if height is None:
            height = max(min_height, text_height + 2 * self.PAD_Y) + gap
        return width, height

    def _colors(self):
        """The (fill, border, text) colours for the button's current state."""
        t = self._theme
        if not self._enabled:
            return t.disabled_fill, blend(t.disabled_fill, t.disabled_text, 0.5), t.disabled_text
        if self._style == "primary":
            fill, border, text = t.gold, t.gold, t.on_gold
            hover_fill = blend(t.gold, "#FFFFFF", 0.2)
        else:
            fill, border, text = t.raised, t.gold_ring, t.text
            hover_fill = blend(t.raised, t.gold, 0.15)
        if self._pressed:
            fill = blend(fill, "#000000", 0.18)
        elif self._hover:
            fill = hover_fill
        return fill, border, text

    def _redraw(self):
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 1:  # not shown on screen yet: use the size we asked for
            width = int(self["width"])
            height = int(self["height"])

        gap = self.RING_GAP
        fill, border, text_color = self._colors()

        if self._has_focus and self._enabled:
            # The focus ring sits just outside the button.
            ring = rounded_rect_points(1, 1, width - 2, height - 2, self.RADIUS + gap - 1)
            self.create_polygon(ring, fill="", outline=self._theme.focus, width=2)
        shape = rounded_rect_points(gap, gap, width - gap - 1, height - gap - 1, self.RADIUS)
        self.create_polygon(shape, fill=fill, outline=border, width=2)
        self.create_text(width / 2, height / 2, text=self._text, font=self._font,
                         fill=text_color, justify="center")

    # ----- Mouse and keyboard -----

    def _on_enter(self, event):
        if self._enabled:
            self._hover = True
            self._redraw()

    def _on_leave(self, event):
        self._hover = False
        self._pressed = False
        self._redraw()

    def _on_press(self, event):
        if self._enabled:
            self._pressed = True
            self._redraw()

    def _on_release(self, event):
        # Like a real button: it only counts if the mouse is still on it.
        was_pressed = self._pressed
        self._pressed = False
        self._redraw()
        inside = 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height()
        if was_pressed and inside:
            self.invoke()

    def _show_focus(self, has_focus):
        self._has_focus = has_focus
        self._redraw()

    def _on_key(self, event):
        if not self._enabled:
            return
        # Show a short "pressed" flash so keyboard users see it worked.
        self._pressed = True
        self._redraw()
        self.after(120, self._end_key_flash)
        self.invoke()

    def _end_key_flash(self):
        self._pressed = False
        if self.winfo_exists():
            self._redraw()


class SpaceBackground(tk.Canvas):
    """A starry outer-space background for a screen.

    A screen puts its widgets on top of this canvas. Depending on the
    theme it draws a faint grid, stars (some with a little sparkle),
    soft nebula clouds, a constellation and a small ringed planet.

    The stars come from a fixed random "seed", so they stay in the same
    places every time the screen is redrawn or the theme changes.
    """

    SKY_PER_STAR = 2400   # one star for every this many square pixels
    GRID_SIZE = 48        # distance between grid lines, in pixels

    # The Big Dipper, scaled to fit a 1 x 1 box: star positions, then
    # which stars are joined by lines.
    DIPPER_STARS = [(0.0, 0.22), (0.17, 0.16), (0.32, 0.25), (0.47, 0.33),
                    (0.55, 0.62), (0.82, 0.66), (0.86, 0.38)]
    DIPPER_LINES = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]

    def __init__(self, parent, theme, seed=361, nebulas=(), planet=None,
                 constellation=None, **options):
        """Create the background.

        Positions are fractions of the canvas size (0 = left/top, 1 = right/bottom),
        so the decorations stay in place when the window is resized:
          nebulas       - list of (x, y, radius) for the nebula clouds
          planet        - (x, y, radius) for the ringed planet, or None
          constellation - (x, y, size) for the Big Dipper, or None
        Each decoration is only drawn if the theme has a colour for it.
        """
        super().__init__(parent, bg=theme.background, highlightthickness=0,
                         bd=0, **options)
        self._theme = theme
        self._seed = seed
        self._nebulas = list(nebulas)
        self._planet = planet
        self._constellation = constellation
        self.bind("<Configure>", lambda event: self.redraw())

    def set_theme(self, theme):
        """Redraw the sky in another theme."""
        self._theme = theme
        self.configure(bg=theme.background)
        self.redraw()

    def redraw(self):
        """Draw the whole sky again (everything tagged "space")."""
        self.delete("space")
        width, height = self.winfo_width(), self.winfo_height()
        if width <= 1:
            return  # not on screen yet; <Configure> will call us again
        rng = random.Random(self._seed)  # same seed = same stars every time

        self._draw_grid(width, height)
        self._draw_nebulas(width, height)
        self._draw_stars(width, height, rng)
        self._draw_constellation(width, height)
        self._draw_planet(width, height)
        # Keep the sky behind anything else drawn on this canvas.
        self.tag_lower("space")

    # ----- The parts of the sky -----

    def _draw_grid(self, width, height):
        color = self._theme.grid
        if not color:
            return
        for x in range(0, width, self.GRID_SIZE):
            self.create_line(x, 0, x, height, fill=color, tags="space")
        for y in range(0, height, self.GRID_SIZE):
            self.create_line(0, y, width, y, fill=color, tags="space")

    def _draw_nebulas(self, width, height):
        colors = self._theme.nebula
        if not colors:
            return
        for index, (fx, fy, fr) in enumerate(self._nebulas):
            color = colors[index % len(colors)]
            self.draw_glow(fx * width, fy * height, fr * min(width, height), color, 0.9)

    def draw_glow(self, x, y, radius, color, strength=1.0, steps=18):
        """A soft round glow: circles that get brighter towards the middle.

        Tkinter can't draw see-through colours, so the glow is made of
        many circles, each one a little closer to `color`.
        """
        for i in range(steps):
            amount = strength * ((i + 1) / steps) ** 1.6
            r = radius * (1 - i / steps)
            self.create_oval(x - r, y - r, x + r, y + r, outline="",
                             fill=blend(self._theme.background, color, amount),
                             tags="space")

    def _draw_stars(self, width, height, rng):
        t = self._theme
        for _ in range(width * height // self.SKY_PER_STAR):
            x, y = rng.uniform(0, width), rng.uniform(0, height)
            size = rng.choice((1, 1, 1, 1.5, 1.5, 2, 2.5))
            color = blend(t.star_dim, t.star, rng.random() ** 2)
            self.create_oval(x - size, y - size, x + size, y + size,
                             fill=color, outline="", tags="space")
            if rng.random() < 0.06:
                # A few bright stars get a little four-point sparkle.
                arm = size * 3.5
                self.create_line(x - arm, y, x + arm, y, fill=color, tags="space")
                self.create_line(x, y - arm, x, y + arm, fill=color, tags="space")

    def _draw_constellation(self, width, height):
        color = self._theme.constellation
        if not color or self._constellation is None:
            return
        fx, fy, fsize = self._constellation
        size = fsize * min(width, height)
        points = [(fx * width + px * size, fy * height + py * size)
                  for px, py in self.DIPPER_STARS]
        for a, b in self.DIPPER_LINES:
            self.create_line(*points[a], *points[b], fill=color, width=1.5, tags="space")
        for x, y in points:
            self.create_oval(x - 3, y - 3, x + 3, y + 3, fill=self._theme.star,
                             outline="", tags="space")

    def _draw_planet(self, width, height):
        color = self._theme.planet
        if not color or self._planet is None:
            return
        fx, fy, fr = self._planet
        x, y, r = fx * width, fy * height, fr * min(width, height)
        ring = self._theme.gold_ring
        box = (x - r * 2.1, y - r * 0.55, x + r * 2.1, y + r * 0.55)
        # Back half of the ring, then the planet, then the front half,
        # so the ring looks like it goes around the planet.
        self.create_arc(*box, start=0, extent=180, style="arc", outline=ring,
                        width=2, tags="space")
        self.create_oval(x - r, y - r, x + r, y + r, fill=color, outline="", tags="space")
        self.create_oval(x - r * 0.55, y - r * 0.7, x - r * 0.05, y - r * 0.25,
                         fill=blend(color, "#FFFFFF", 0.25), outline="", tags="space")
        self.create_arc(*box, start=180, extent=180, style="arc", outline=ring,
                        width=2, tags="space")
