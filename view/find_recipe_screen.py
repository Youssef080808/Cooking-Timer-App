"""The Find Recipe screen: the list of local recipes.

Step 3: a placeholder so the screens can be switched. The recipe list,
Load Recipes, Select and Cancel are added in step 5.
"""

from view.widgets import Screen


class FindRecipeScreen(Screen):
    """The Find Recipe screen.

    Actions it reports (a controller connects them with screen.connect(...)):
      add_recipe - the + Add Recipe button was pressed
      go_back    - the Go Back button was pressed
    """

    def __init__(self, parent, theme, fonts):
        super().__init__(parent, theme, fonts, seed=2, constellation=(0.82, 0.62, 0.14))
        self.add_recipe_button = self.add_button("+ Add Recipe", "add_recipe")
        self.go_back_button = self.add_button("Go Back", "go_back")

    def draw_content(self, width, height):
        t = self.theme
        self.create_text(width / 2, 70, text="Find Recipe", font=self.fonts.title,
                         fill=t.text, tags="content")
        self.create_text(width / 2, 104, text="(placeholder: the recipe list, Load Recipes, Select and Cancel come in step 5)",
                         font=self.fonts.body, fill=t.text_muted, tags="content")
        # Same places as the wireframe: Add Recipe top-right (where
        # "Get online Rec" was), Go Back bottom-right.
        self.place_widget(self.add_recipe_button, width - 24, 24, anchor="ne")
        self.place_widget(self.go_back_button, width - 24, height - 24, anchor="se")
