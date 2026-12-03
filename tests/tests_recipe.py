# unit tests for the Recipe class (checking each field, and turning it into a dict and back)
# and the RecipeBook class (reading and writing the recipe file)
# the RecipeBook tests use their own temporary folder so the real data/recipes.json is never touched
# run from the top folder of the repo: python3 -m unittest discover -s tests -v

import json
import os
import tempfile
import unittest

from model.recipe import Recipe, RecipeError
from model.recipe_book import RecipeBook, RecipeFileError


# creates a valid recipe, so each test only changes the part it's checking
def make_recipe(name="Toast", author="Youssof", time_seconds=180, ingredients=None, steps=None):
    # a list as a default value would be shared between calls, so None is used instead
    if ingredients is None:
        ingredients = ["2 slices of bread", "Butter"]
    if steps is None:
        steps = ["Toast the bread", "Spread the butter"]
    return Recipe(name, author, time_seconds, ingredients, steps)


# tests for one recipe and its rules
class TestRecipe(unittest.TestCase):

    # a good recipe keeps its values, trims the spaces and drops the blank lines
    def test_valid_recipe(self):
        recipe = make_recipe(name=" Toast ", ingredients=["Bread", "", "Butter"],
                             steps=["Toast the bread", "  "])

        self.assertEqual(recipe.name, "Toast")
        self.assertEqual(recipe.author, "Youssof")
        self.assertEqual(recipe.time_seconds, 180)
        self.assertEqual(recipe.ingredients, ["Bread", "Butter"])
        self.assertEqual(recipe.steps, ["Toast the bread"])

    # empty name, and the error says the name box is the wrong one
    def test_empty_name(self):
        # cm keeps the error that was raised so we can check its field after
        with self.assertRaises(RecipeError) as cm:
            make_recipe(name="")
        self.assertEqual(cm.exception.field, "name")

    # name can be up to 60 characters
    def test_name_length(self):
        recipe = make_recipe(name="a" * 60)
        self.assertEqual(len(recipe.name), 60)

        with self.assertRaises(RecipeError):
            make_recipe(name="a" * 61)

    # time has to be from 1 second to 24 h
    def test_bad_time(self):
        # True is there because Python treats it as 1, and the code rejects it on purpose
        for bad_time in [0, 86401, True]:
            with self.subTest(time_seconds=bad_time):
                with self.assertRaises(RecipeError) as cm:
                    make_recipe(time_seconds=bad_time)
                self.assertEqual(cm.exception.field, "time")

    # ingredients that are only blank lines count as no ingredients
    def test_blank_ingredients(self):
        with self.assertRaises(RecipeError) as cm:
            make_recipe(ingredients=["", " "])
        self.assertEqual(cm.exception.field, "ingredients")

    # to_dict then from_dict gives back the same recipe (this is how it's saved and loaded)
    def test_round_trip(self):
        recipe = make_recipe()
        loaded = Recipe.from_dict(recipe.to_dict())

        self.assertEqual(loaded.name, recipe.name)
        self.assertEqual(loaded.author, recipe.author)
        self.assertEqual(loaded.time_seconds, recipe.time_seconds)
        self.assertEqual(loaded.ingredients, recipe.ingredients)
        self.assertEqual(loaded.steps, recipe.steps)

    # a recipe from the file that is missing its steps
    def test_from_dict_missing_steps(self):
        data = make_recipe().to_dict()
        del data["steps"]
        with self.assertRaises(RecipeError):
            Recipe.from_dict(data)

    # search ignores capitals, and an empty search matches every recipe
    def test_search(self):
        recipe = make_recipe(name="Chocolate Chip Cookies")

        self.assertTrue(recipe.matches("coo"))
        self.assertTrue(recipe.matches("COO"))
        self.assertTrue(recipe.matches(""))
        self.assertFalse(recipe.matches("pizza"))


# tests for the recipe book and the recipe file
class TestRecipeBook(unittest.TestCase):

    # runs before every test: new temporary folder with the recipe file path inside it
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "recipes.json") # file doesn't exist yet
        self.book = RecipeBook(self.path)

    # runs after every test: deletes the temporary folder and everything in it
    def tearDown(self):
        self.temp_dir.cleanup()

    # adding a recipe saves it to the file, and a new book reading the same file gets it back
    # (covers both writing and reading the recipe file)
    def test_add_saves_to_file(self):
        self.book.add(make_recipe("Toast"))

        # new book, so the only way it knows the recipe is from the file
        new_book = RecipeBook(self.path)
        new_book.load()
        self.assertEqual(len(new_book), 1)
        self.assertEqual(new_book.get(0).name, "Toast")

    # two recipes can't have the same name, even with different capitals
    def test_duplicate_name(self):
        self.book.add(make_recipe("Toast"))
        with self.assertRaises(RecipeError):
            self.book.add(make_recipe("toast"))
        self.assertEqual(len(self.book), 1)

    # missing file: load raises and the book is empty, then adding a recipe creates the file
    def test_missing_file(self):
        with self.assertRaises(RecipeFileError):
            self.book.load()
        self.assertEqual(len(self.book), 0)

        self.book.add(make_recipe())
        self.assertTrue(os.path.exists(self.path))

    # damaged file: load raises, and the old file is kept as a .bak before anything new is saved
    def test_damaged_file_keeps_backup(self):
        with open(self.path, "w") as f:
            f.write("not json")

        with self.assertRaises(RecipeFileError):
            self.book.load()

        self.book.add(make_recipe())

        # check the backup has what was in the damaged file
        backup = self.path + ".bak"
        self.assertTrue(os.path.exists(backup))
        with open(backup) as f:
            self.assertEqual(f.read(), "not json")

    # broken recipes and repeated names are skipped when loading
    def test_skipped_entries(self):
        good = make_recipe("Toast").to_dict()
        broken = make_recipe("Pasta").to_dict()
        del broken["steps"] # missing steps

        # good is in the file twice, so the second one has the same name
        with open(self.path, "w") as f:
            json.dump({"recipes": [good, broken, good]}, f)

        skipped = self.book.load()
        self.assertEqual(skipped, 2)
        self.assertEqual(len(self.book), 1)


# runs only this file's tests: python3 -m tests.tests_recipe (from the top folder)
if __name__ == "__main__":
    unittest.main()