"""The Find Recipe screen: the list of local recipes with a preview.

Layout (option B, built on the wireframe):
    [Load Recipes]          Find Recipe            [+ Add Recipe]
    +--------------------------+  +-----------------------------+
    | Search [_____________]   |  | Banana Bread                |
    | Recipe            Time   |  | by Claude (AI) · 1 h        |
    | Soft-Boiled Eggs  6 min  |  | Ingredients                 |
    | Banana Bread      1 h  <-|  |  • 3 ripe bananas ...       |
    |  ...                     |  | Steps                       |
    +--------------------------+  |  1. Heat the oven ...       |
                status line       +-----------------------------+
    [Select]                    [Cancel]                [Go Back]
"""

import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

from view.error_popup import ErrorPopup
from view.theme import blend
from view.widgets import Screen, rounded_rect_points

EMPTY_PREVIEW = "Click a recipe in the list to see its ingredients and steps here."


class FindRecipeScreen(Screen):
    """The Find Recipe screen.

    Actions it reports (a controller connects them with screen.connect(...)):
      load                    - Load Recipes was pressed
      add_recipe              - + Add Recipe was pressed
      search_changed(text)    - the text in the search box changed
      highlight_changed(key)  - a different recipe was highlighted (None = none)
      select                  - Select was pressed (or Enter / double-click on a recipe)
      cancel                  - Cancel was pressed
      go_back                 - Go Back was pressed
    """

    TOP = 82            # where the two panels start
    BOTTOM_ROOM = 104   # room under the panels for the status line and buttons

    def __init__(self, parent, theme, fonts):
        super().__init__(parent, theme, fonts, seed=2)
        self._status_text = ""
        self._status_kind = "normal"

        self.load_button = self.add_button("Load Recipes", "load")
        self.add_recipe_button = self.add_button("+ Add Recipe", "add_recipe")

        # The search box: filters the list by name as the user types.
        self._search_text = tk.StringVar()
        self.search_box = tk.Entry(self, textvariable=self._search_text, font=self.fonts.body,
                                   relief="flat", bd=4, highlightthickness=2)
        self._search_text.trace_add("write", lambda *args: self.fire(
            "search_changed", self._search_text.get()))

        # The recipe list. A frame around it shows the blue focus ring.
        self._style = ttk.Style(self)
        self._style.theme_use("clam")   # the only built-in ttk look whose colours can be changed
        self.list_frame = tk.Frame(self, highlightthickness=2)
        self.recipe_list = ttk.Treeview(self.list_frame, style="Recipes.Treeview",
                                        columns=("time",), selectmode="browse")
        self.recipe_list.heading("#0", text="Recipe", anchor="w")
        self.recipe_list.heading("time", text="Time", anchor="w")
        self.recipe_list.column("time", width=110, stretch=False, anchor="w")
        list_bar = ttk.Scrollbar(self.list_frame, orient="vertical",
                                 style="Recipes.Vertical.TScrollbar",
                                 command=self.recipe_list.yview)
        self.recipe_list.configure(yscrollcommand=list_bar.set)
        self.recipe_list.grid(row=0, column=0, sticky="nsew")
        list_bar.grid(row=0, column=1, sticky="ns")
        self.list_frame.rowconfigure(0, weight=1)
        self.list_frame.columnconfigure(0, weight=1)
        self.recipe_list.bind("<<TreeviewSelect>>", lambda event: self.fire(
            "highlight_changed", self.highlighted_key()))
        self.recipe_list.bind("<Double-1>", self._on_double_click)
        self.recipe_list.bind("<Return>", lambda event: self.fire("select"))
        self.recipe_list.bind("<KP_Enter>", lambda event: self.fire("select"))
        self.recipe_list.bind("<FocusIn>", self._on_list_focus)
        self.recipe_list.bind("<FocusOut>", lambda event: self._color_list_frame())

        # The preview of the highlighted recipe (read-only text).
        self.preview_frame = tk.Frame(self)
        self.preview = tk.Text(self.preview_frame, wrap="word", bd=0, highlightthickness=0,
                               padx=12, pady=8, spacing1=2, spacing3=2, cursor="arrow",
                               font=self.fonts.body, takefocus=0)
        preview_bar = ttk.Scrollbar(self.preview_frame, orient="vertical",
                                    style="Recipes.Vertical.TScrollbar",
                                    command=self.preview.yview)
        self.preview.configure(yscrollcommand=preview_bar.set)
        self.preview.grid(row=0, column=0, sticky="nsew")
        preview_bar.grid(row=0, column=1, sticky="ns")
        self.preview_frame.rowconfigure(0, weight=1)
        self.preview_frame.columnconfigure(0, weight=1)

        self.select_button = self.add_button("Select", "select", style="primary", width=170)
        self.cancel_button = self.add_button("Cancel", "cancel", width=170)
        self.go_back_button = self.add_button("Go Back", "go_back", width=170)

        self._apply_theme_to_widgets()
        self.show_preview(None)

    # ----- Things the controller calls -----

    def show_recipes(self, rows):
        """Fill the list. rows = [(key, name, time_text), ...] in the order to show.

        The highlight is cleared (the controller is told through highlight_changed).
        """
        self.recipe_list.delete(*self.recipe_list.get_children())
        for number, (key, name, time_text) in enumerate(rows):
            self.recipe_list.insert("", "end", iid=key, text="  " + name, values=(time_text,),
                                    tags=("odd",) if number % 2 else ())
        self.clear_highlight()

    def highlighted_key(self):
        """The key of the highlighted recipe, or None if nothing is highlighted."""
        selection = self.recipe_list.selection()
        return selection[0] if selection else None

    def highlight(self, key):
        """Highlight one recipe (and scroll to it); its preview is shown."""
        self.recipe_list.selection_set(key)
        self.recipe_list.focus(key)
        self.recipe_list.see(key)

    def clear_search(self):
        self._search_text.set("")

    def clear_highlight(self):
        self.recipe_list.selection_set(())
        self.fire("highlight_changed", None)

    def show_preview(self, name, subtitle="", ingredients=(), steps=()):
        """Show a recipe on the right, or the "click a recipe" hint if name is None."""
        text = self.preview
        text.configure(state="normal")
        text.delete("1.0", "end")
        if name is None:
            text.insert("end", EMPTY_PREVIEW, "muted")
        else:
            text.insert("end", name + "\n", "title")
            text.insert("end", subtitle + "\n", "muted")
            text.insert("end", "Ingredients\n", "heading")
            for item in ingredients:
                text.insert("end", f"•  {item}\n", "item")
            text.insert("end", "Steps\n", "heading")
            for number, step in enumerate(steps, 1):
                text.insert("end", f"{number}.  {step}\n", "item")
        text.configure(state="disabled")   # read-only: the user can't type in it
        text.yview_moveto(0)

    def show_status(self, text, kind="normal"):
        """Show a line of text above the buttons: "normal" or "error"."""
        self._status_text = text
        self._status_kind = kind
        self.update_label("status", text=text, fill=self._status_color())

    def show_error(self, title, message):
        """Show the error popup and wait until the user presses OK."""
        ErrorPopup(self, self.theme, self.fonts, title, message).show()

    def set_theme(self, theme):
        super().set_theme(theme)
        self._apply_theme_to_widgets()

    # ----- Drawing -----

    def draw_content(self, width, height):
        t = self.theme
        self.place_widget(self.load_button, 24, 14, anchor="nw")
        self.place_widget(self.add_recipe_button, width - 24, 14, anchor="ne")
        self.create_label(width / 2, 42, text="Find Recipe", font=self.fonts.heading,
                          fill=t.accent_text)

        top, bottom = self.TOP, height - self.BOTTOM_ROOM
        split = 24 + int((width - 48) * 0.55)       # the list gets a little more room
        self._panel(24, top, split - 8, bottom)
        self._panel(split + 4, top, width - 24, bottom)

        # Left panel: the search box, then the list under it.
        self.create_text(38, top + 28, text="Search", anchor="w", font=self.fonts.body,
                         fill=t.text, tags="content")
        self.place_widget(self.search_box, 104, top + 28, anchor="w",
                          width=split - 8 - 14 - 104)
        list_top = top + 54
        list_width = split - 8 - 14 - 34
        self.place_widget(self.list_frame, 34, list_top, anchor="nw",
                          width=list_width, height=bottom - 10 - list_top)
        self.recipe_list.column("#0", width=list_width - 110 - 24)

        # Right panel: the preview.
        self.place_widget(self.preview_frame, split + 14, top + 10, anchor="nw",
                          width=width - 24 - split - 28, height=bottom - top - 20)

        self.create_label(width / 2, height - 84, tag="status", text=self._status_text,
                          font=self.fonts.body, fill=self._status_color())
        self.place_widget(self.select_button, 24, height - 14, anchor="sw")
        self.place_widget(self.cancel_button, width / 2, height - 14, anchor="s")
        self.place_widget(self.go_back_button, width - 24, height - 14, anchor="se")

    def _panel(self, x1, y1, x2, y2):
        t = self.theme
        self.create_polygon(rounded_rect_points(x1, y1, x2, y2, 20), fill=t.surface,
                            outline=blend(t.surface, t.gold_ring, 0.45), width=2, tags="content")

    def _status_color(self):
        return self.theme.error if self._status_kind == "error" else self.theme.text_muted

    # ----- Colours of the Tk / ttk widgets -----

    def _apply_theme_to_widgets(self):
        t, fonts = self.theme, self.fonts
        row_height = tkfont.Font(font=fonts.body).metrics("linespace") + 14
        s = self._style
        s.configure("Recipes.Treeview", background=t.surface, fieldbackground=t.surface,
                    foreground=t.text, rowheight=row_height, font=fonts.body, borderwidth=0,
                    bordercolor=t.surface, lightcolor=t.surface, darkcolor=t.surface)
        s.configure("Recipes.Treeview.Heading", background=t.raised, foreground=t.accent_text,
                    font=fonts.small + ("bold",), relief="flat", borderwidth=0)
        s.map("Recipes.Treeview.Heading", background=[("active", t.raised)])
        s.map("Recipes.Treeview", background=[("selected", t.gold)],
              foreground=[("selected", t.on_gold)])
        s.configure("Recipes.Vertical.TScrollbar", background=t.raised, troughcolor=t.surface,
                    arrowcolor=t.text, bordercolor=t.surface, lightcolor=t.raised,
                    darkcolor=t.raised, gripcount=0)
        # A scroll bar with nothing to scroll counts as "disabled"; keep it in theme colours.
        s.map("Recipes.Vertical.TScrollbar",
              background=[("disabled", t.surface), ("pressed", t.gold_ring),
                          ("active", blend(t.raised, t.gold, 0.25))],
              arrowcolor=[("disabled", t.gold_soft)])
        self.recipe_list.tag_configure("odd", background=blend(t.surface, t.raised, 0.45))

        self.search_box.configure(bg=t.raised, fg=t.text, insertbackground=t.text,
                                  highlightbackground=t.gold_ring, highlightcolor=t.focus,
                                  selectbackground=t.gold, selectforeground=t.on_gold)
        self.list_frame.configure(bg=t.surface)
        self._color_list_frame()
        self.preview_frame.configure(bg=t.surface)
        self.preview.configure(bg=t.surface, fg=t.text, selectbackground=t.gold,
                               selectforeground=t.on_gold)
        self.preview.tag_configure("title", font=fonts.heading, foreground=t.accent_text)
        self.preview.tag_configure("muted", font=fonts.small, foreground=t.text_muted)
        self.preview.tag_configure("heading", font=fonts.button, foreground=t.accent_text,
                                   spacing1=10)
        self.preview.tag_configure("item", lmargin1=8, lmargin2=28)

    def _color_list_frame(self, has_focus=False):
        """A blue ring around the list while it has keyboard focus."""
        t = self.theme
        color = t.focus if has_focus else t.surface
        self.list_frame.configure(highlightbackground=color, highlightcolor=color)

    # ----- Keyboard and mouse on the list -----

    def _on_list_focus(self, event):
        self._color_list_frame(True)
        # So the arrow keys work straight away, start from the first recipe.
        items = self.recipe_list.get_children()
        if items and not self.recipe_list.focus():
            self.recipe_list.focus(items[0])

    def _on_double_click(self, event):
        row = self.recipe_list.identify_row(event.y)
        if row:   # only on a recipe, not on the heading or empty space
            self.recipe_list.selection_set(row)
            self.recipe_list.focus(row)
            self.fire("select")
