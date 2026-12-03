"""RecipeController: connects the Find Recipe screen to the RecipeBook."""

from model.kitchen_timer import format_friendly
from model.recipe_book import RecipeFileError

NO_RECIPE_TITLE = "No recipe chosen"
NO_RECIPE_MESSAGE = "Please click one recipe in the list to highlight it, then press Select."


class RecipeController:
    """Its only job: the recipes on the Find Recipe screen.

    It loads the recipe file into the list (straight away, and again when
    Load Recipes is pressed), filters the list as the user searches, shows
    the highlighted recipe, and on Select asks the timer controller to set
    the timer to the recipe's time.
    """

    def __init__(self, book, screen, timer_controller):
        """book: the RecipeBook, screen: the FindRecipeScreen,
        timer_controller: used to set the timer when a recipe is selected."""
        self.book = book
        self.screen = screen
        self.timer_controller = timer_controller
        self._search = ""

        screen.connect(load=self.load, search_changed=self.search,
                       highlight_changed=self.show_highlighted, select=self.select,
                       cancel=self.cancel)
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
