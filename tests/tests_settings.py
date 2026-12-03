# unit tests for the Settings class (light/dark theme)

import os
import tempfile
import unittest

from model.settings import Settings

# test for the settings
class TestSettings(unittest.TestCase):

    # helper function that runs before every test that makes a new temp empty folder
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "settings.json") # path to settings.json in the temp folder (file doens't exist yet)
        self.settings = Settings(self.path)

    #  helper function that runs after every test that deletes the temporary folder and everything in it
    def tearDown(self):
        self.temp_dir.cleanup()

    # test for the settings on first time opening the app (should be on dark theme)
    def test_missing_file_keeps_dark(self):
        self.settings.load()
        self.assertEqual(self.settings.theme, "dark")

    # test to check if the chosen theme was saved from last time
    def test_remembers_theme(self):
        self.settings.set_theme("light")
        self.settings.save()

        # opening the app again and checking settings
        reopen_settings = Settings(self.path)
        reopen_settings.load()
        self.assertEqual(reopen_settings.theme, "light")

    # test for dark and light mode settings (no other setting allowed)
    def test_unknown_theme_raises(self):
        with self.assertRaises(ValueError):
            self.settings.set_theme("green")

    # test for damaged settings file ( file should be ignored and the theme should be dark)
    def test_damaged_file_keeps_dark(self):
        with open(self.path, "w") as f:
            f.write("not json")

        self.settings.load()
        self.assertEqual(self.settings.theme, "dark")


# runs only this file's tests (python3 -m tests.tests_settings)
if __name__ == "__main__":
    unittest.main()