"""The Dial & Preset screen: the first screen the user sees.

Layout (following the wireframe):
    START                 [ dial ]                 STOP
              [- 5 min]   00:25:00   [+ 5 min]
                     Ready. Press START
                  [ 0] h  [25] min  [ 0] s
    [ 30 s ] [ 1 min ] [ 5 min ]    [  Find  ]
    [10 min] [15 min ] [60 min ]    [ Recipe ]
"""

import tkinter as tk

from view.dial_face import DialFace
from view.widgets import Screen, rounded_rect_points
from view.theme import blend

# The preset buttons: (label, seconds), smallest to largest.
PRESETS = [("30 s", 30), ("1 min", 60), ("5 min", 5 * 60),
           ("10 min", 10 * 60), ("15 min", 15 * 60), ("60 min", 60 * 60)]


class DialScreen(Screen):
    """The Dial & Preset screen.

    Actions it reports (a controller connects them with screen.connect(...)):
      start                   - START was pressed (it says RESUME while paused)
      stop                    - STOP was pressed (it says CANCEL while paused)
      preset(seconds)         - a preset button was pressed
      step(direction)         - the - (direction -1) or + (direction +1) button
      dial_changed(seconds)   - the user moved the dial to a new time
      boxes_changed(h, m, s)  - the user typed or clicked in the time boxes
      boxes_done              - the user left the time boxes
      find_recipe             - Find Recipe was pressed
    """

    PANEL_HEIGHT = 136

    def __init__(self, parent, theme, fonts):
        super().__init__(parent, theme, fonts, seed=1, constellation=(0.035, 0.40, 0.15))
        self._seconds = 0                # the time being shown
        self._status_text = ""
        self._status_kind = "normal"     # "normal", "error" or "alert"
        self._message_on_flash = False

        self.start_button = self.add_button("START", "start", style="primary", width=170)
        self.stop_button = self.add_button("STOP", "stop", width=170)
        self.dial = DialFace(self, theme, fonts,
                             on_change=lambda seconds: self.fire("dial_changed", seconds))
        # The - and + buttons are made with the longest label so they are
        # wide enough for every label; the real labels are set by the controller.
        self.minus_button = self.add_button("− 30 min", "step", args=(-1,))
        self.plus_button = self.add_button("+ 30 min", "step", args=(1,))
        # Buttons that sit on the sky (their corners must follow the flash colour).
        self._sky_buttons = [self.start_button, self.stop_button,
                             self.minus_button, self.plus_button]

        # The hours / minutes / seconds boxes.
        self._box_values = [tk.StringVar(value="0") for _ in range(3)]
        self.boxes = [self._make_box(var, highest)
                      for var, highest in zip(self._box_values, (24, 59, 59))]

        self.preset_buttons = [self.add_button(label, "preset", args=(seconds,), surface="surface")
                               for label, seconds in PRESETS]
        self.find_button = self.add_button("Find\nRecipe", "find_recipe", surface="surface",
                                           width=168, height=self.PANEL_HEIGHT - 16)

    # ----- Things the controller calls -----

    def show_time(self, seconds, fraction_left, update_boxes=True):
        """Show the time on the dial, the readout and (unless the user is typing) the boxes."""
        self._seconds = seconds
        self.dial.show(seconds, fraction_left)
        hours, rest = divmod(seconds, 3600)
        minutes, secs = divmod(rest, 60)
        self.update_label("readout", text=self._readout_text())
        if update_boxes:
            for var, value in zip(self._box_values, (hours, minutes, secs)):
                var.set(str(value))

    def show_status(self, text, kind="normal"):
        """Show a line of text under the time: "normal", "error" or "alert" (time's up)."""
        self._status_text = text
        self._status_kind = kind
        self.update_label("status", text=text, font=self._status_font(),
                          fill=self._status_color())

    def set_step_buttons(self, step_label, minus_enabled, plus_enabled):
        """Set the - and + labels (e.g. "5 min") and turn them on or off."""
        self.minus_button.set_text(f"− {step_label}")
        self.plus_button.set_text(f"+ {step_label}")
        self.minus_button.set_enabled(minus_enabled)
        self.plus_button.set_enabled(plus_enabled)

    def set_controls(self, start_enabled, stop_enabled, editing_enabled,
                     stop_label="STOP", start_label="START"):
        """Turn buttons on or off. Editing = the dial, the boxes and the presets.

        While the timer is paused, stop_label is "CANCEL" and start_label is "RESUME".
        """
        self.start_button.set_text(start_label)
        self.start_button.set_enabled(start_enabled)
        self.stop_button.set_text(stop_label)
        self.stop_button.set_enabled(stop_enabled)
        self.dial.set_editable(editing_enabled)
        for box in self.boxes:
            box.configure(state="normal" if editing_enabled else "disabled")
        for button in self.preset_buttons:
            button.set_enabled(editing_enabled)

    def mark_boxes(self, has_error):
        """Give the time boxes a red border while what was typed is wrong."""
        t = self.theme
        for box in self.boxes:
            box.configure(highlightbackground=t.error if has_error else t.gold_ring)

    def show_time_up_frame(self, flash_color, sun_extra=0, ring_ages=(), message_on_flash=False):
        """Draw one frame of the "time's up" effect, or clear it (flash_color None, no rings)."""
        self.set_flash(flash_color)
        self.dial.set_flash(flash_color)
        self.dial.set_supernova(sun_extra, ring_ages)
        for button in self._sky_buttons:
            button.configure(bg=flash_color or self.theme.background)
        self._message_on_flash = message_on_flash
        self.itemconfigure("status", fill=self._status_color())

    def set_theme(self, theme):
        super().set_theme(theme)
        self.dial.set_theme(theme)
        for box in self.boxes:
            self._color_box(box)

    # ----- Drawing -----

    def draw_content(self, width, height):
        t = self.theme
        mid = width / 2

        self.place_widget(self.start_button, 24, 14, anchor="nw")
        self.place_widget(self.stop_button, width - 24, 14, anchor="ne")
        self.place_widget(self.dial, mid, 6, anchor="n")

        # The time in big digits, with - and + on each side.
        readout_y = 340
        self.create_label(mid, readout_y, tag="readout", text=self._readout_text(),
                          font=self.fonts.clock, fill=t.text)
        self.place_widget(self.minus_button, mid - 132, readout_y, anchor="e")
        self.place_widget(self.plus_button, mid + 132, readout_y, anchor="w")

        # The status line, in words (so it doesn't rely on colour alone).
        self.create_label(mid, readout_y + 40, tag="status", text=self._status_text,
                          font=self._status_font(), fill=self._status_color())

        # The hours / minutes / seconds boxes and their labels.
        boxes_y = readout_y + 80
        x = mid - 176
        for box, label in zip(self.boxes, ("h", "min", "s")):
            self.place_widget(box, x, boxes_y, anchor="w")
            self.create_label(x + 76, boxes_y, text=label, anchor="w", font=self.fonts.body,
                              fill=t.text)
            x += 126
        self.create_label(mid, boxes_y + 36, font=self.fonts.small, fill=t.text_muted,
                          text="Drag the gold hand or the little planet, type in the boxes, "
                               "or use the arrow keys on the dial")

        # The preset panel at the bottom, with Find Recipe on its right.
        x1, x2 = 24, width - 24
        y2 = height - 14
        y1 = y2 - self.PANEL_HEIGHT
        self.create_polygon(rounded_rect_points(x1, y1, x2, y2, 22), fill=t.surface,
                            outline=blend(t.surface, t.gold_ring, 0.45), width=2, tags="content")
        self.place_widget(self.find_button, x2 - 12, y1 + 8, anchor="ne")
        area = (x2 - 12 - 168 - 14) - (x1 + 12)      # room left of Find Recipe
        button_width = int((area - 2 * 8) / 3)
        for i, button in enumerate(self.preset_buttons):
            button.configure(width=button_width)
            self.place_widget(button, x1 + 12 + (i % 3) * (button_width + 8),
                              y1 + 8 + (i // 3) * 60, anchor="nw")

    def _readout_text(self):
        hours, rest = divmod(self._seconds, 3600)
        minutes, secs = divmod(rest, 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"

    def _status_font(self):
        return self.fonts.heading if self._status_kind == "alert" else self.fonts.body

    def _status_color(self):
        t = self.theme
        if self._status_kind == "error":
            return t.error
        if self._status_kind == "alert":
            # Gold is hard to read on the gold flash, so use the normal text colour then.
            return t.text if self._message_on_flash else t.accent_text
        return t.text_muted

    # ----- The time boxes -----

    def _make_box(self, variable, highest):
        box = tk.Spinbox(self, from_=0, to=highest, width=3, textvariable=variable,
                         justify="center", font=self.fonts.button, relief="flat", bd=0,
                         highlightthickness=2, wrap=False,
                         command=self._boxes_changed)        # the little arrows
        box.bind("<KeyRelease>", lambda event: self._boxes_changed())   # typing
        box.bind("<FocusOut>", lambda event: self.fire("boxes_done"))
        self._color_box(box)
        return box

    def _color_box(self, box):
        t = self.theme
        box.configure(bg=t.raised, fg=t.text, buttonbackground=t.raised,
                      insertbackground=t.text, highlightbackground=t.gold_ring,
                      highlightcolor=t.focus, selectbackground=t.gold,
                      selectforeground=t.on_gold, disabledbackground=t.disabled_fill,
                      disabledforeground=t.disabled_text)

    def _boxes_changed(self):
        self.fire("boxes_changed", *(var.get() for var in self._box_values))
