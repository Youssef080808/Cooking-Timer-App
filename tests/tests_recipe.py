# unit tests for the Recipe class and RecipeBook class

import json
import os
import tempfile
import unittest

from model.recipe import Recipe, RecipeError
from model.recipe_book import RecipeBook, RecipeFileError


# helper function to create a recipe
def make_recipe(name="Toast", author="Youssof", time_seconds=180, ingredients=None, steps=None):

    # if ingredients or steps is None then add a default value
    # the default list is not in the parameter since it would get shared between every call
    if ingredients is None:
        ingredients = ["2 slices of bread", "Butter"]
    if steps is None:
        steps = ["Toast the bread", "Spread the butter"]
    return Recipe(name, author, time_seconds, ingredients, steps)


# tests for a single recipe 
class TestRecipe(unittest.TestCase):

    # test for different inputs to make a recipe (trimming and empty ingredients/steps/strings) 
    def test_valid_recipe(self):

        recipe = make_recipe(name=" Toast ", ingredients=["Bread", "", "Butter"], steps=["Toast the bread", "  "])

        self.assertEqual(recipe.name, "Toast")
        self.assertEqual(recipe.author, "Youssof")
        self.assertEqual(recipe.time_seconds, 180)
        self.assertEqual(recipe.ingredients, ["Bread", "Butter"])
        self.assertEqual(recipe.steps, ["Toast the bread"])

    # test for an empty recipe name
    def test_empty_name(self):

        with self.assertRaises(RecipeError) as err:
            make_recipe(name="")
        # check if right field gets the error (right box outlined, name)
        self.assertEqual(err.exception.field, "name")

    # test for length of recipe name (max 60)
    def test_name_length(self):
        recipe = make_recipe(name="a" * 60)
        self.assertEqual(len(recipe.name), 60)

        # name with 61 chars should raise an error
        with self.assertRaises(RecipeError) as err:
            make_recipe(name="a" * 61)
        # check if right field gets the error (right box outlined, name)
        self.assertEqual(err.exception.field, "name")

    # test for time inputs (from 1 second up to 24 hours)
    def test_bad_time(self):

        # the 0 and 86401 should give an error, from 1 second up to 24 hours is allowed
        # True should also give an error, since Python counts True as 1 but it's not a real time
        for time in [0, 86401, True]: # 24 hours = 86,400 secs
            with self.subTest(time_seconds=time):
                with self.assertRaises(RecipeError) as err:
                    make_recipe(time_seconds=time)

                # check if right field gets the error (right box outlined, time)
                self.assertEqual(err.exception.field, "time")

    # test for empty/blank ingredients
    def test_blank_ingredients(self):
        with self.assertRaises(RecipeError) as err:
            make_recipe(ingredients=["", " "])

        # check if right field gets the error (right box outlined, ingredients) 
        self.assertEqual(err.exception.field, "ingredients")

    # test for the saving and loading of a recipe (recipe is converted to a dict and back again)
    def test_round_trip(self):
        recipe = make_recipe()
        loaded = Recipe.from_dict(recipe.to_dict())

        # check if each field is still the same after saving and loading
        self.assertEqual(loaded.name, recipe.name)
        self.assertEqual(loaded.author, recipe.author)
        self.assertEqual(loaded.time_seconds, recipe.time_seconds)
        self.assertEqual(loaded.ingredients, recipe.ingredients)
        self.assertEqual(loaded.steps, recipe.steps)

    # test for missing steps in a recipe
    def test_from_dict_missing_steps(self):
        data = make_recipe().to_dict()
        del data["steps"] # delete steps key
        
        with self.assertRaises(RecipeError):
            Recipe.from_dict(data)

    # test for the search matching (ignores capital letters and every recipe available when search is empty)
    def test_search(self):
        recipe = make_recipe(name="Chocolate Chip Cookies")

        self.assertTrue(recipe.matches("coo"))
        self.assertTrue(recipe.matches("COO"))
        self.assertTrue(recipe.matches(""))
        self.assertFalse(recipe.matches("pizza"))


# tests for the recipe book and the recipe file
class TestRecipeBook(unittest.TestCase):

    # helper function that runs before every test that makes a new temp empty folder 
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "recipes.json") # path to recipes.json in the temp folder (file doesn't exist yet)
        self.book = RecipeBook(self.path)

    #  helper function that runs after every test that deletes the temporary folder and everything in it
    def tearDown(self):
        self.temp_dir.cleanup()

    # test for writing and reading a recipe file 
    # adding a recipe should save it to the file, and a new book reading the same file should get it back
    def test_add_saves_to_file(self):
        self.book.add(make_recipe("Toast"))

        # a new book is created, so the only way to know the recipe is to read the file
        new_book = RecipeBook(self.path)
        new_book.load()
        self.assertEqual(len(new_book), 1) 
        self.assertEqual(new_book.get(0).name, "Toast")

    # test for duplicate recipe names (capitals don't count as different names)
    def test_duplicate_name(self):

        # adding two names with different capitalization should raise an error
        self.book.add(make_recipe("Toast"))
        with self.assertRaises(RecipeError):
            self.book.add(make_recipe("toast"))
        self.assertEqual(len(self.book), 1)

    # test for a missing recipes file
    def test_missing_file(self):

        # load raises an error if file is missing
        with self.assertRaises(RecipeFileError):
            self.book.load()
        self.assertEqual(len(self.book), 0)

        # adding a recipe should create the file
        self.book.add(make_recipe())

        # check if the file exists after adding a recipe
        self.assertTrue(os.path.exists(self.path))

    # test for a damaged recipes file
    # the old file is kept as a .bak before anything new is saved
    def test_damaged_file_keeps_backup(self):

        with open(self.path, "w") as f:
            f.write("not json")

        # loading the damaged file should raise an error
        with self.assertRaises(RecipeFileError):
            self.book.load()

        self.book.add(make_recipe())

        # check the backup has what was in the damaged file
        backup = self.path + ".bak"
        self.assertTrue(os.path.exists(backup))
        with open(backup) as f:
            self.assertEqual(f.read(), "not json")

    # test for broken recipes and repeated names (should be skipped when loading the file)
    def test_skipped_entries(self):
        good = make_recipe("Toast").to_dict()
        bad = make_recipe("Pasta").to_dict()
        del bad["steps"] # delete steps so the bad recipe is missing them

        # good is in the file twice, so the second one has the same name
        with open(self.path, "w") as f:
            json.dump({"recipes": [good, bad, good]}, f)

        skipped = self.book.load()
        self.assertEqual(skipped, 2)
        self.assertEqual(len(self.book), 1)


# runs only this file's tests  (python3 -m tests.tests_recipe)
if __name__ == "__main__":
    unittest.main()