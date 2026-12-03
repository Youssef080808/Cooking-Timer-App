"""One recipe, and the rules that make a recipe valid."""

from model.cooking_timer import MAX_SECONDS

# The names of the fields a recipe has in the recipe file.
FIELDS = ("name", "author", "time_seconds", "ingredients", "steps")

# Longest text allowed in each field. These keep the screens readable
# and stop an accidental huge paste from filling the recipe file.
MAX_NAME = 60
MAX_AUTHOR = 40
MAX_ITEM = 200    # one ingredient or one step
MAX_ITEMS = 50    # most ingredients (or steps) in one recipe


class RecipeError(ValueError):
    """Raised when recipe data breaks a rule.

    The message is written for the user, so the controller can show it
    in a popup as it is. `field` says which part is wrong ("name",
    "author", "time", "ingredients" or "steps"), so the Add Recipe form
    can outline that box in red. It is None when no single part is wrong.
    """

    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


class Recipe:
    """A recipe: name, author, estimated time, ingredients and steps.

    Everything is checked when the Recipe is created, so any Recipe
    object in the app is known to be valid.
    """

    def __init__(self, name, author, time_seconds, ingredients, steps):
        self.name = _clean_line(name, "Name", MAX_NAME, "name")
        self.author = _clean_line(author, "Author", MAX_AUTHOR, "author")
        self.time_seconds = _check_time(time_seconds)
        self.ingredients = _clean_list(ingredients, "ingredient")
        self.steps = _clean_list(steps, "step")

    def to_dict(self):
        """Turn the recipe into a plain dict so it can be saved as JSON."""
        return {
            "name": self.name,
            "author": self.author,
            "time_seconds": self.time_seconds,
            "ingredients": list(self.ingredients),
            "steps": list(self.steps),
        }

    @classmethod
    def from_dict(cls, data):
        """Build a Recipe from one entry of the recipe file.

        Raises RecipeError if the entry is missing a field or breaks a rule.
        """
        if not isinstance(data, dict):
            raise RecipeError("A recipe in the file isn't in the right format.")
        missing = [field for field in FIELDS if field not in data]
        if missing:
            raise RecipeError("A recipe in the file is missing: " + ", ".join(missing))
        return cls(data["name"], data["author"], data["time_seconds"],
                   data["ingredients"], data["steps"])

    def matches(self, search_text):
        """True if the name contains `search_text` (ignoring capitals and
        spaces around it). Empty search text matches every recipe."""
        return search_text.strip().casefold() in self.name.casefold()

    def __str__(self):
        return self.name

    def __repr__(self):
        # Shown when printing a Recipe while debugging or testing.
        return f"Recipe({self.name!r}, {self.time_seconds} s)"


# ----- Checking each field -----

def _clean_line(value, label, max_length, field):
    """Check a one-line text field (name or author) and trim extra spaces."""
    if not isinstance(value, str):
        raise RecipeError(f"{label} must be text.", field)
    text = value.strip()
    if not text:
        raise RecipeError(f"{label} can't be empty.", field)
    if "\n" in text or "\r" in text:
        raise RecipeError(f"{label} must be on one line.", field)
    if len(text) > max_length:
        raise RecipeError(f"{label} can't be longer than {max_length} characters.", field)
    return text


def _check_time(value):
    """Check the estimated time: a whole number of seconds that fits on the timer."""
    # In Python, True and False count as the numbers 1 and 0, so rule them out.
    if isinstance(value, bool) or not isinstance(value, int):
        raise RecipeError("The estimated time must be a whole number of seconds.", "time")
    if not 1 <= value <= MAX_SECONDS:
        raise RecipeError("The estimated time must be between 1 second and 24 hours.", "time")
    return value


def _clean_list(items, word):
    """Check the ingredients or the steps.

    Blank lines are dropped. There must be at least one item left, and
    each item must be one line of text.
    """
    field = word + "s"          # "ingredients" or "steps"
    if not isinstance(items, (list, tuple)):
        raise RecipeError(f"The {word}s must be a list.", field)
    cleaned = []
    for item in items:
        if not isinstance(item, str):
            raise RecipeError(f"Each {word} must be text.", field)
        text = item.strip()
        if not text:
            continue  # ignore blank lines
        if "\n" in text or "\r" in text:
            raise RecipeError(f"Each {word} must be on one line.", field)
        if len(text) > MAX_ITEM:
            raise RecipeError(f"Each {word} can't be longer than {MAX_ITEM} characters.", field)
        cleaned.append(text)
    if not cleaned:
        raise RecipeError(f"Add at least one {word}.", field)
    if len(cleaned) > MAX_ITEMS:
        raise RecipeError(f"A recipe can't have more than {MAX_ITEMS} {word}s.", field)
    return cleaned
