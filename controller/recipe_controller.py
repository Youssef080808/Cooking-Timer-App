"""RecipeController: connects the Find Recipe screen to the RecipeBook."""

from model.cooking_timer import TimerError, format_friendly, time_from_parts
from model.recipe import Recipe, RecipeError
from model.recipe_book import RecipeFileError

NO_RECIPE_TITLE = "No recipe chosen"
NO_RECIPE_MESSAGE = "Please click one recipe in the list to highlight it, then press Select."
CANT_SAVE_TITLE = "Can't save this recipe yet"


class RecipeController:
    """Its only job: the recipes (the Find Recipe and Add Recipe screens).

    It loads the recipe file into the list (straight away, and again when
    Load Recipes is pressed), filters the list as the user searches, shows
    the highlighted recipe, on Select asks the timer controller to set the
    timer to the recipe's time, and saves new recipes from the Add Recipe form.
    """

    def __init__(self, book, screen, add_screen, timer_controller, show_screen):
        """book: the RecipeBook, screen: the FindRecipeScreen,
        add_screen: the AddRecipeScreen,
        timer_controller: used to set the timer when a recipe is selected,
        show_screen: the app's function for switching screens ("find", "add")."""
        self.book = book
        self.screen = screen
        self.add_screen = add_screen
        self.timer_controller = timer_controller
        self.show_screen = show_screen
        self._search = ""

        screen.connect(load=self.load, search_changed=self.search,
                       highlight_changed=self.show_highlighted, select=self.select,
                       cancel=self.cancel, add_recipe=self.open_add_form)
        add_screen.connect(save=self.save_new_recipe, cancel=self.cancel_add)
        self.load()   # the list fills by itself when the app starts

    # ----- Loading and searching -----

    def load(self):
        """Read the recipe file again and show the list."""
        try:
            skipped = self.book.load()
        except RecipeFileError as error:
            self._show_list()
            self.screen.show_status(str(error).replace("\n", " "), "error")
            return
        self._show_list()
        message = f"{len(self.book)} recipes loaded"
        if skipped:
            message += f" ({skipped} broken ones in the file were skipped)"
        self.screen.show_status(message + ". Click one to see it.")

    def search(self, text):
        """Show only the recipes whose name contains the search text."""
        self._search = text
        count = self._show_list()
        if not text.strip():
            self.screen.show_status(f"{len(self.book)} recipes. Click one to see it.")
        elif count == 0:
            self.screen.show_status(f'No recipe names contain "{text.strip()}".')
        else:
            self.screen.show_status(f'{count} of {len(self.book)} recipes match "{text.strip()}".')

    def _show_list(self):
        """Put the matching recipes in the list (in the file's order). Returns how many."""
        rows = [(str(index), recipe.name, format_friendly(recipe.time_seconds))
                for index, recipe in enumerate(self.book.recipes())
                if recipe.matches(self._search)]
        self.screen.show_recipes(rows)
        return len(rows)

    # ----- Highlight, Select and Cancel -----

    def show_highlighted(self, key):
        """Show the highlighted recipe in the preview (or the hint if none)."""
        if key is None:
            self.screen.show_preview(None)
            return
        recipe = self.book.get(int(key))
        self.screen.show_preview(recipe.name,
                                 f"by {recipe.author}  ·  {format_friendly(recipe.time_seconds)}",
                                 recipe.ingredients, recipe.steps)

    def select(self):
        """Set the timer to the highlighted recipe's time."""
        key = self.screen.highlighted_key()
        if key is None:
            # Bad selection (storyboard): popup with OK, then back to this screen.
            self.screen.show_error(NO_RECIPE_TITLE, NO_RECIPE_MESSAGE)
            return
        recipe = self.book.get(int(key))
        if self.timer_controller.is_counting_down():
            self.screen.show_status("The timer is counting down. Stop or cancel it on the "
                                    "Dial screen before choosing a recipe.", "error")
            return
        self.timer_controller.set_time(recipe.time_seconds)
        self.screen.show_status(f"{recipe.name} selected: the timer is set to "
                                f"{format_friendly(recipe.time_seconds)}. "
                                f"Press Go Back to start it.")

    def cancel(self):
        """Clear the highlighted recipe (the timer is not changed)."""
        self.screen.clear_highlight()
        self.screen.show_status("Nothing highlighted. Click a recipe to see it.")

    # ----- Adding a recipe -----

    def open_add_form(self):
        """+ Add Recipe: show the empty form."""
        self.add_screen.clear()
        self.show_screen("add")
        self.add_screen.focus_first()

    def cancel_add(self):
        """Cancel on the form: back to Find Recipe (asks first if something was typed)."""
        if self.add_screen.has_text() and not self.add_screen.ask_discard():
            return
        self.show_screen("find")

    def save_new_recipe(self):
        """Save on the form: check everything, save it to the file, go back to the list."""
        form = self.add_screen.values()
        self.add_screen.mark_wrong(None)

        # The time boxes are read first, but a problem there is only reported
        # after the name and author, so mistakes come up in the form's order.
        try:
            seconds = time_from_parts(form["hours"], form["minutes"], form["seconds"])
            time_problem = None
        except TimerError as error:
            seconds, time_problem = 0, str(error)

        try:
            recipe = Recipe(form["name"], form["author"], seconds,
                            form["ingredients"], form["steps"])
            self.book.add(recipe)        # also checks the name isn't taken, and saves the file
        except RecipeError as error:
            message = time_problem if error.field == "time" and time_problem else str(error)
            self.add_screen.show_error(CANT_SAVE_TITLE, message, error.field)
            return
        except RecipeFileError as error:
            self.add_screen.show_error("Recipe not saved", str(error).replace("\n", " "))
            return

        # Back to the list, with the search cleared so the new recipe can be seen.
        self.screen.clear_search()
        self._search = ""
        self._show_list()
        self.screen.highlight(str(len(self.book) - 1))   # it was added at the end
        self.screen.show_status(f"{recipe.name} was saved and added to the end of the list.")
        self.show_screen("find")
