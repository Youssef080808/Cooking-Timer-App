"""The error popup (design A: a gold card in a small window).

It shows what went wrong, in words, with a coral "!" badge and an OK
button:

    +----------------------------------------------+
    |  (!)  No recipe chosen                       |
    |       Please click one recipe in the list    |
    |       to highlight it, then press Select.    |
    |                                     [  OK  ] |
    +----------------------------------------------+

While it is open the rest of the app can't be used (it is "modal").
OK, Enter, Space or Escape close it, and the user is back where they were.
The title bar around it is drawn by the computer, so it looks a little
different on Windows and macOS.
"""

import tkinter as tk

from view.widgets import Screen, rounded_rect_points


class ErrorPopup(tk.Toplevel):
    """A small modal window with a title, a message and an OK button."""

    def __init__(self, parent, theme, fonts, title, message):
        root = parent.winfo_toplevel()
        super().__init__(root)
        self.title("Cooking Timer")       # the text in the computer's title bar
        self.transient(root)              # stays on top of the app window
        self.resizable(False, False)
        self.configure(bg=theme.background)

        self._card = _PopupCard(self, theme, fonts, title, message)
        self._card.connect(ok=self.close)
        self._card.pack()

        self.protocol("WM_DELETE_WINDOW", self.close)   # the title bar's close button
        self.bind("<Escape>", lambda event: self.close())
        self._centre_over(root)

    def show(self):
        """Show the popup and wait until the user closes it."""
        self.wait_visibility()             # it must be on screen before it can grab
        self.grab_set()                    # block the rest of the app
        # Take the keyboard focus even if the computer gave it to another
        # window, so Enter or Space presses OK straight away.
        self._card.ok_button.focus_force()
        self.wait_window()

    def close(self):
        self.grab_release()
        self.destroy()

    def _centre_over(self, root):
        self.update_idletasks()
        x = root.winfo_rootx() + (root.winfo_width() - self.winfo_reqwidth()) // 2
        y = root.winfo_rooty() + (root.winfo_height() - self.winfo_reqheight()) // 3
        self.geometry(f"+{max(0, x)}+{max(0, y)}")


class _PopupCard(Screen):
    """The inside of the popup: starry sky, rounded card, badge, text and OK."""

    WIDTH = 460
    TEXT_LEFT = 104          # where the title and message start
    MIN_HEIGHT = 200

    def __init__(self, parent, theme, fonts, title, message):
        super().__init__(parent, theme, fonts, seed=11, width=self.WIDTH, height=self.MIN_HEIGHT)
        self._title = title
        self._message = message
        self.ok_button = self.add_button("OK", "ok", style="primary", width=130, surface="surface")
        # Make the popup tall enough for the whole message.
        probe = self.create_text(0, 0, text=message, anchor="nw", font=fonts.body,
                                 width=self._text_width())
        x1, y1, x2, y2 = self.bbox(probe)
        self.delete(probe)
        self.configure(height=max(self.MIN_HEIGHT, 84 + (y2 - y1) + 92))

    def draw_content(self, width, height):
        t = self.theme
        self.create_polygon(rounded_rect_points(12, 12, width - 12, height - 12, 22),
                            fill=t.surface, outline=t.gold_ring, width=2, tags="content")
        # The "!" badge: an icon as well as words, so it doesn't rely on colour.
        self.create_oval(36, 40, 84, 88, fill=t.error, outline="", tags="content")
        self.create_text(60, 64, text="!", font=(self.fonts.title[0], 24, "bold"),
                         fill=t.background, tags="content")
        self.create_text(self.TEXT_LEFT, 52, text=self._title, anchor="nw",
                         font=self.fonts.heading, fill=t.text, tags="content")
        self.create_text(self.TEXT_LEFT, 84, text=self._message, anchor="nw",
                         width=self._text_width(), font=self.fonts.body,
                         fill=t.text_muted, tags="content")
        self.place_widget(self.ok_button, width - 30, height - 26, anchor="se")

    def _text_width(self):
        return self.WIDTH - self.TEXT_LEFT - 36
