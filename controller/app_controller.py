"""AppController: starts the app, switches screens and switches light/dark."""

import os
import tkinter as tk
from tkinter import messagebox

from controller.recipe_controller import RecipeController
from controller.timer_controller import TimerController
from model.kitchen_timer import KitchenTimer
from model.recipe_book import RecipeBook
from model.settings import Settings, SettingsFileError
from view.theme import Fonts, other_theme, theme_by_name
from view.widgets import TopBar
from view.dial_screen import DialScreen
from view.find_recipe_screen import FindRecipeScreen
from view.add_recipe_screen import AddRecipeScreen

WINDOW_SIZE = (820, 700)   # starting size of the window, in pixels
MIN_SIZE = (760, 700)      # the window can't be made smaller than this (fits the dial screen)


class AppController:
    """Looks after the app as a whole. Its only jobs are to:
      * build the window, the top bar and the three screens,
      * switch between screens (following the storyboard),
      * switch between the light and dark themes and remember the choice.

    The timer has its own TimerController and the recipes have their own
    RecipeController, so this class doesn't grow into a "God" class.
    """

    def __init__(self, data_folder):
        # Model: the remembered light/dark choice.
        self.settings = Settings(os.path.join(data_folder, "settings.json"))
        self.settings.load()
        self.theme = theme_by_name(self.settings.theme)

        # The window.
        self.root = tk.Tk()
        self.root.title("Cooking Timer")
        self.root.configure(bg=self.theme.background)
        self._size_and_centre_window()
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)   # the screens take all the spare room
        self.fonts = Fonts(self.root)

        # Views: the top bar, then the three screens in the same spot.
        self.top_bar = TopBar(self.root, self.theme, self.fonts)
        self.top_bar.grid(row=0, column=0, sticky="ew")
        self.screens = {
            "dial": DialScreen(self.root, self.theme, self.fonts),
            "find": FindRecipeScreen(self.root, self.theme, self.fonts),
            "add": AddRecipeScreen(self.root, self.theme, self.fonts),
        }
        for screen in self.screens.values():
            screen.grid(row=1, column=0, sticky="nsew")

        # What the navigation buttons do (from the storyboard).
        self.top_bar.connect(toggle_theme=self.toggle_theme)
        self.screens["dial"].connect(find_recipe=lambda: self.show_screen("find"))
        self.screens["find"].connect(go_back=lambda: self.show_screen("dial"),
                                     add_recipe=lambda: self.show_screen("add"))
        self.screens["add"].connect(cancel=lambda: self.show_screen("find"))

        # The timer (model) and the controller that runs it.
        self.timer_controller = TimerController(
            KitchenTimer(), self.screens["dial"],
            on_time_up=lambda: self.show_screen("dial"))

        # The recipe book (model) and the controller for the Find Recipe screen.
        self.recipe_controller = RecipeController(
            RecipeBook(os.path.join(data_folder, "recipes.json")),
            self.screens["find"], self.timer_controller)

        # Ask before closing if the timer is still counting down or ringing.
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self.current_screen = None
        self.show_screen("dial")

    def run(self):
        """Show the window and wait for the user (until the window is closed)."""
        self.root.mainloop()

    def close(self):
        """Close the app (after asking, if the timer is still going)."""
        if self.timer_controller.is_busy():
            if not messagebox.askyesno("Close Cooking Timer?",
                                       "The timer is still going. Close the app anyway?",
                                       parent=self.root):
                return
        self.root.destroy()

    # ----- Switching screens -----

    def show_screen(self, name):
        """Show one screen ("dial", "find" or "add") and hide the others.

        Hidden screens are taken off the window, not just covered up,
        so the Tab key only moves between buttons the user can see.
        """
        for key, screen in self.screens.items():
            if key == name:
                screen.grid()
            else:
                screen.grid_remove()
        self.current_screen = name
        self.screens[name].focus_set()   # Tab starts from the new screen

    # ----- Light and dark -----

    def toggle_theme(self):
        """Switch between the light and dark themes, and remember the choice."""
        self.theme = other_theme(self.theme)
        self.root.configure(bg=self.theme.background)
        self.top_bar.set_theme(self.theme)
        for screen in self.screens.values():
            screen.set_theme(self.theme)

        self.settings.set_theme(self.theme.name)
        try:
            self.settings.save()
        except SettingsFileError:
            pass  # the theme still changes now; it just won't be remembered next time

    # ----- Helpers -----

    def _size_and_centre_window(self):
        width, height = WINDOW_SIZE
        x = max(0, (self.root.winfo_screenwidth() - width) // 2)
        y = max(0, (self.root.winfo_screenheight() - height) // 3)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(*MIN_SIZE)
