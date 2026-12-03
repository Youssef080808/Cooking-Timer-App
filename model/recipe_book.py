"""The recipe book: reads and writes the local recipe file (recipes.json)."""

import json
import os
import shutil

from model.recipe import Recipe, RecipeError


class RecipeFileError(Exception):
    """Raised when the recipe file can't be read or saved.

    The message is written for the user, so the controller can show it
    in a popup as it is.
    """


class RecipeBook:
    """Holds the list of recipes and keeps it in step with the recipe file.

    The file is JSON and looks like this:
        {"recipes": [
            {"name": "...", "author": "...", "time_seconds": 390,
             "ingredients": ["...", "..."], "steps": ["...", "..."]}
        ]}
    """

    def __init__(self, file_path):
        self.file_path = file_path
        self._recipes = []
        # True when the file exists but couldn't be read. Before saving
        # over it, a backup copy is kept so nothing the user wrote is lost.
        self._file_was_unreadable = False

    # ----- Reading -----

    def load(self):
        """Load (or reload) every recipe from the file.

        Returns how many recipes were skipped because they were broken or
        had the same name as one already loaded.

        Raises RecipeFileError if the file is missing or can't be read at
        all. The book is then empty, and adding a recipe creates a new file.
        """
        self._recipes = []
        self._file_was_unreadable = False

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            raise RecipeFileError(
                "The recipe file wasn't found, so the list is empty.\n"
                "Use Add Recipe to start a new one.") from None
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            self._file_was_unreadable = True
            raise RecipeFileError(self._unreadable_message()) from None

        entries = data.get("recipes") if isinstance(data, dict) else None
        if not isinstance(entries, list):
            self._file_was_unreadable = True
            raise RecipeFileError(self._unreadable_message())

        skipped = 0
        for entry in entries:
            try:
                recipe = Recipe.from_dict(entry)
            except RecipeError:
                skipped += 1  # broken entry: leave it out
                continue
            if self.has_name(recipe.name):
                skipped += 1  # same name twice: keep only the first
                continue
            self._recipes.append(recipe)
        return skipped

    def recipes(self):
        """A copy of the recipe list, in the order of the file."""
        return list(self._recipes)

    def get(self, index):
        """The recipe at position `index` in the list (IndexError if there is none)."""
        return self._recipes[index]

    def has_name(self, name):
        """True if a recipe with this name is already in the book (ignoring case)."""
        wanted = name.strip().casefold()
        return any(recipe.name.casefold() == wanted for recipe in self._recipes)

    def __len__(self):
        return len(self._recipes)

    # ----- Writing -----

    def add(self, recipe):
        """Add a new recipe and save the file straight away.

        Raises RecipeError if a recipe with the same name already exists,
        or RecipeFileError if the file can't be saved. If saving fails,
        the recipe is taken back out so the list still matches the file.
        """
        if not isinstance(recipe, Recipe):
            raise TypeError("add() needs a Recipe object")
        if self.has_name(recipe.name):
            raise RecipeError(f'There is already a recipe called "{recipe.name}".', "name")
        self._recipes.append(recipe)
        try:
            self.save()
        except RecipeFileError:
            self._recipes.pop()
            raise

    def save(self):
        """Write every recipe to the file.

        The recipes are written to a temporary file first, which then
        replaces the real one. If the app stops half-way, the old file
        is still whole.
        """
        temp_path = self.file_path + ".tmp"
        data = {"recipes": [recipe.to_dict() for recipe in self._recipes]}
        try:
            folder = os.path.dirname(os.path.abspath(self.file_path))
            os.makedirs(folder, exist_ok=True)
            if self._file_was_unreadable and os.path.exists(self.file_path):
                # Keep the file we couldn't read, in case the user wants it back.
                shutil.copyfile(self.file_path, self.file_path + ".bak")
                self._file_was_unreadable = False
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
            os.replace(temp_path, self.file_path)
        except OSError:
            # Tidy up the half-written temporary file, if there is one.
            try:
                os.remove(temp_path)
            except OSError:
                pass  # there was nothing to tidy up
            raise RecipeFileError(
                "The recipe couldn't be saved.\n"
                "Check that the data folder isn't read-only.") from None

    def _unreadable_message(self):
        name = os.path.basename(self.file_path)
        return (f"The recipe file couldn't be read, so the list is empty.\n"
                f"Your file is kept: before anything new is saved, a copy "
                f"goes to {name}.bak.")
