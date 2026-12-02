"""The Add Recipe screen: a form for writing and saving a new recipe.

Step 3: a placeholder so the screens can be switched. The form and the
Save button are added in step 7.
"""

from view.widgets import Screen


class AddRecipeScreen(Screen):
    """The Add Recipe screen.

    Actions it reports (a controller connects them with screen.connect(...)):
      cancel - the Cancel button was pressed (back to Find Recipe)
    """

    def __init__(self, parent, theme, fonts):
        super().__init__(parent, theme, fonts, seed=3, constellation=(0.05, 0.70, 0.14))
        self.cancel_button = self.add_button("Cancel", "cancel")

    def draw_content(self, width, height):
        t = self.theme
        self.create_text(width / 2, 70, text="Add Recipe", font=self.fonts.title,
                         fill=t.text, tags="content")
        self.create_text(width / 2, 104, text="(placeholder: the form and the Save button come in step 7)",
                         font=self.fonts.body, fill=t.text_muted, tags="content")
        self.place_widget(self.cancel_button, width - 24, height - 24, anchor="se")
