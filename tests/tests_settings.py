# unit tests for the Settings class (remembering the light/dark theme)
# every test uses its own temporary folder so the real data/settings.json is never touched
# run from the top folder of the repo: python3 -m unittest discover -s tests -v

import os
import tempfile
import unittest

from model.settings import Settings


class TestSettings(unittest.TestCase):

    # runs before every test: new temporary folder with the settings file path inside it
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "settings.json") # file doesn't exist yet
        self.settings = Settings(self.path)

    # runs after every test: deletes the temporary folder and everything in it
    def tearDown(self):
        self.temp_dir.cleanup()

    # no settings file yet (first time the app opens), so it stays on the dark theme
    def test_missing_file_keeps_dark(self):
        self.settings.load()
        self.assertEqual(self.settings.theme, "dark")

    # the theme choice is remembered the next time the app opens
    def test_remembers_theme(self):
        self.settings.set_theme("light")
        self.settings.save()

        # new Settings is like opening the app again
        new_settings = Settings(self.path)
        new_settings.load()
        self.assertEqual(new_settings.theme, "light")

    # only dark and light are allowed
    def test_unknown_theme_raises(self):
        with self.assertRaises(ValueError):
            self.settings.set_theme("blue")

    # damaged settings file is ignored and the theme stays dark
    def test_damaged_file_keeps_dark(self):
        with open(self.path, "w") as f:
            f.write("not json")

        self.settings.load()
        self.assertEqual(self.settings.theme, "dark")


# runs only this file's tests: python3 -m tests.tests_settings (from the top folder)
if __name__ == "__main__":
    unittest.main()