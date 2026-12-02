"""The Dial & Preset screen: the first screen the user sees.

Step 3: a placeholder so the screens can be switched. The dial, the
presets, Start and Stop are added in step 4.
"""

from view.widgets import Screen


class DialScreen(Screen):
    """The Dial & Preset screen.

    Actions it reports (a controller connects them with screen.connect(...)):
      find_recipe - the Find Recipe button was pressed
    """

    def __init__(self, parent, theme, fonts):
        super().__init__(parent, theme, fonts, seed=1, constellation=(0.035, 0.53, 0.15))
        self.find_button = self.add_button("Find\nRecipe", "find_recipe", height=136)

    def draw_content(self, width, height):
        t = self.theme
        self.create_text(width / 2, 70, text="Dial & Preset", font=self.fonts.title,
                         fill=t.text, tags="content")
        self.create_text(width / 2, 104, text="(placeholder: the dial, presets, Start and Stop come in step 4)",
                         font=self.fonts.body, fill=t.text_muted, tags="content")
        self.place_widget(self.find_button, width - 24, height - 24, anchor="se")
