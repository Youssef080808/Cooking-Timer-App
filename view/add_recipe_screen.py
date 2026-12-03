"""The Add Recipe screen: a one-page form for writing a new recipe.

Layout (option A):
                              Add Recipe
    +---------------------------+  +-------------------------------+
    | Name     [______________] |  | Ingredients (one per line)    |
    | Author   [______________] |  | [                           ] |
    | Estimated time            |  | Steps (one per line)          |
    | [ 0] h [ 0] min [ 0] s    |  | [                           ] |
    +---------------------------+  +-------------------------------+
                            status line
    [Save]                                                [Cancel]
"""

import tkinter as tk
from tkinter import messagebox

from view.error_popup import ErrorPopup
from view.theme import blend
from view.widgets import Screen, rounded_rect_points

FIELDS = ("name", "author", "time", "ingredients", "steps")
HELP = "Fill in every box, then press Save. Ingredients and steps: one per line."


class AddRecipeScreen(Screen):
    """The Add Recipe screen.

    Actions it reports (a controller connects them with screen.connect(...)):
      save    - Save was pressed
      cancel  - Cancel was pressed
    """

    TOP = 62            # where the two panels start
    BOTTOM_ROOM = 104   # room under the panels for the status line and buttons

    def __init__(self, parent, theme, fonts):
        super().__init__(parent, theme, fonts, seed=3, constellation=(0.05, 0.78, 0.12))
        self._status_text = HELP
        self._wrong_field = None        # the box outlined in red, if any

        self.name_box = tk.Entry(self, relief="flat", bd=4, highlightthickness=2)
        self.author_box = tk.Entry(self, relief="flat", bd=4, highlightthickness=2)
        self.time_boxes = [tk.Spinbox(self, from_=0, to=highest, width=3, justify="center",
                                      relief="flat", bd=0, highlightthickness=2, wrap=False)
                           for highest in (24, 59, 59)]
        self.ingredients_box = self._make_text_box()
        self.steps_box = self._make_text_box()

        # Which widgets make up each field (used to outline a wrong one in red).
        self._field_widgets = {
            "name": [self.name_box],
            "author": [self.author_box],
            "time": self.time_boxes,
            "ingredients": [self.ingredients_box],
            "steps": [self.steps_box],
        }
        # Typing in a box that was outlined in red takes the red away.
        for field, widgets in self._field_widgets.items():
            for widget in widgets:
                widget.bind("<KeyRelease>", lambda event, f=field: self._unmark(f), add="+")

        self.save_button = self.add_button("Save", "save", style="primary", width=170)
        self.cancel_button = self.add_button("Cancel", "cancel", width=170)
        self._apply_theme_to_widgets()
        self.clear()

    # ----- Things the controller calls -----

    def clear(self):
        """Empty the form (it starts empty on each visit)."""
        for box in (self.name_box, self.author_box):
            box.delete(0, "end")
        for box in self.time_boxes:
            box.delete(0, "end")
            box.insert(0, "0")
        for box in (self.ingredients_box, self.steps_box):
            box.delete("1.0", "end")
        self.mark_wrong(None)
        self.show_status(HELP)

    def values(self):
        """What the user typed, as plain text and lists of lines."""
        hours, minutes, seconds = (box.get() for box in self.time_boxes)
        return {
            "name": self.name_box.get(),
            "author": self.author_box.get(),
            "hours": hours, "minutes": minutes, "seconds": seconds,
            "ingredients": self._lines(self.ingredients_box),
            "steps": self._lines(self.steps_box),
        }

    def has_text(self):
        """True if the user has typed anything (used before throwing it away)."""
        v = self.values()
        typed = [v["name"], v["author"]] + v["ingredients"] + v["steps"]
        times = [v["hours"], v["minutes"], v["seconds"]]
        return any(text.strip() for text in typed) or any(t.strip() not in ("", "0") for t in times)

    def focus_first(self):
        self.name_box.focus_set()

    def mark_wrong(self, field):
        """Outline one field in red ("name", "time", ...), or none with None."""
        self._wrong_field = field
        self._color_fields()

    def show_error(self, title, message, field=None):
        """Outline the wrong box in red, show the error popup, then put the
        cursor in the wrong box so it can be fixed straight away."""
        self.mark_wrong(field)
        ErrorPopup(self, self.theme, self.fonts, title, message).show()
        if field is not None:
            self._field_widgets[field][0].focus_set()

    def ask_discard(self):
        """Ask before throwing away what was typed. True = throw it away."""
        return messagebox.askyesno("Discard this recipe?",
                                   "What you typed in the form will be lost.",
                                   icon="warning", default="no", parent=self)

    def show_status(self, text):
        self._status_text = text
        self.update_label("status", text=text)

    def set_theme(self, theme):
        super().set_theme(theme)
        self._apply_theme_to_widgets()

    # ----- Drawing -----

    def draw_content(self, width, height):
        t = self.theme
        self.create_label(width / 2, 34, text="Add Recipe", font=self.fonts.heading,
                          fill=t.accent_text)
        top, bottom = self.TOP, height - self.BOTTOM_ROOM
        split = 24 + int((width - 48) * 0.43)
        self._panel(24, top, split - 6, bottom)
        self._panel(split + 6, top, width - 24, bottom)

        # Left panel: name, author and time.
        left, box_width = 42, split - 6 - 18 - 42
        self._label(left, top + 30, "Name")
        self.place_widget(self.name_box, left, top + 48, anchor="nw", width=box_width)
        self._label(left, top + 110, "Author")
        self.place_widget(self.author_box, left, top + 128, anchor="nw", width=box_width)
        self._label(left, top + 190, "Estimated time")
        x = left
        for box, unit in zip(self.time_boxes, ("h", "min", "s")):
            self.place_widget(box, x, top + 226, anchor="w")
            self.create_text(x + 68, top + 226, text=unit, anchor="w", font=self.fonts.body,
                             fill=t.text, tags="content")
            x += 104
        self._label(left, top + 262, "The timer is set to this time", hint=True)
        self._label(left, top + 284, "when the recipe is selected.", hint=True)

        # Right panel: ingredients above steps.
        right, text_width = split + 24, width - 24 - 18 - (split + 24)
        self._label(right, top + 30, "Ingredients", hint_after="(one per line)")
        self.place_widget(self.ingredients_box, right, top + 46, anchor="nw",
                          width=text_width, height=176)
        self._label(right, top + 246, "Steps", hint_after="(one per line)")
        self.place_widget(self.steps_box, right, top + 262, anchor="nw",
                          width=text_width, height=bottom - 16 - (top + 262))

        self.create_label(width / 2, height - 84, tag="status", text=self._status_text,
                          font=self.fonts.body, fill=t.text_muted)
        self.place_widget(self.save_button, 24, height - 14, anchor="sw")
        self.place_widget(self.cancel_button, width - 24, height - 14, anchor="se")

    def _panel(self, x1, y1, x2, y2):
        t = self.theme
        self.create_polygon(rounded_rect_points(x1, y1, x2, y2, 20), fill=t.surface,
                            outline=blend(t.surface, t.gold_ring, 0.45), width=2, tags="content")

    def _label(self, x, y, text, hint=False, hint_after=None):
        t = self.theme
        item = self.create_text(x, y, text=text, anchor="w", tags="content",
                                font=self.fonts.small if hint else self.fonts.button,
                                fill=t.text_muted if hint else t.text)
        if hint_after:
            x2 = self.bbox(item)[2]
            self.create_text(x2 + 8, y, text=hint_after, anchor="w", font=self.fonts.small,
                             fill=t.text_muted, tags="content")

    # ----- The form's boxes -----

    def _make_text_box(self):
        box = tk.Text(self, wrap="word", padx=8, pady=6, bd=0, highlightthickness=2, undo=True)
        # In a text box, Tab would type a tab. Make it move to the next box
        # instead, so the whole form can be used from the keyboard.
        box.bind("<Tab>", lambda event: self._move_focus(event.widget.tk_focusNext()))
        box.bind("<Shift-Tab>", lambda event: self._move_focus(event.widget.tk_focusPrev()))
        return box

    @staticmethod
    def _move_focus(widget):
        widget.focus_set()
        return "break"

    @staticmethod
    def _lines(text_box):
        return text_box.get("1.0", "end-1c").split("\n")

    def _unmark(self, field):
        if self._wrong_field == field:
            self.mark_wrong(None)

    def _apply_theme_to_widgets(self):
        t, fonts = self.theme, self.fonts
        common = dict(bg=t.raised, fg=t.text, insertbackground=t.text, highlightcolor=t.focus,
                      selectbackground=t.gold, selectforeground=t.on_gold)
        for box in (self.name_box, self.author_box):
            box.configure(font=fonts.body, **common)
        for box in (self.ingredients_box, self.steps_box):
            box.configure(font=fonts.body, **common)
        for box in self.time_boxes:
            box.configure(font=fonts.button, buttonbackground=t.raised, **common)
        self._color_fields()

    def _color_fields(self):
        """Gold borders, and a red border on the field that is wrong."""
        t = self.theme
        for field, widgets in self._field_widgets.items():
            wrong = field == self._wrong_field
            for widget in widgets:
                # A wrong box stays red even while the cursor is in it.
                widget.configure(highlightbackground=t.error if wrong else t.gold_ring,
                                 highlightcolor=t.error if wrong else t.focus)
