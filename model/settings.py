"""The user's preferences, remembered between runs in data/settings.json.

For now the only preference is the light/dark theme.
"""

import json
import os

THEME_NAMES = ("dark", "light")
DEFAULT_THEME = "dark"   # like the design picture


class SettingsFileError(Exception):
    """Raised when the settings file can't be saved."""


class Settings:
    """Reads and writes the settings file.

    The file is JSON and looks like this:  {"theme": "dark"}
    """

    def __init__(self, file_path):
        self.file_path = file_path
        self.theme = DEFAULT_THEME

    def load(self):
        """Read the settings file.

        If the file is missing or broken, the defaults are used without
        any message: settings are only preferences, so a bad settings
        file should never stop the app from starting.
        """
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return  # keep the defaults
        if isinstance(data, dict) and data.get("theme") in THEME_NAMES:
            self.theme = data["theme"]

    def set_theme(self, name):
        """Change the theme preference ("dark" or "light")."""
        if name not in THEME_NAMES:
            raise ValueError(f"Unknown theme: {name!r}")
        self.theme = name

    def save(self):
        """Write the settings to the file.

        Like the recipe file, it is written to a temporary file first and
        then swapped in, so a crash can't leave a half-written file.
        Raises SettingsFileError if it can't be saved.
        """
        temp_path = self.file_path + ".tmp"
        try:
            folder = os.path.dirname(os.path.abspath(self.file_path))
            os.makedirs(folder, exist_ok=True)
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump({"theme": self.theme}, file, indent=2)
            os.replace(temp_path, self.file_path)
        except OSError:
            try:
                os.remove(temp_path)
            except OSError:
                pass  # there was nothing to tidy up
            raise SettingsFileError("The settings couldn't be saved.") from None
