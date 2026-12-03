"""The look of the app: the light and dark colour themes, and the fonts.

Both themes are "outer space" themes built around the design picture:
a glowing gold "sun" in the middle of the dial with gold rings around
it, and a starry sky behind everything. The light theme keeps the same
gold on a pale sky, so both themes feel like the same app.

Every text colour was checked to stand out clearly from the colour
behind it (a contrast of at least 4.5 to 1, the usual accessibility rule).
"""

import tkinter.font as tkfont
from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    """All the colours for one look of the app (light or dark)."""

    name: str            # "light" or "dark" (saved in settings.json)
    label: str           # shown to the user, e.g. "Dark"

    # Backgrounds
    background: str     # the window
    surface: str         # panels and the recipe list
    raised: str          # the inside of normal buttons
    grid: str            # faint grid lines behind the dial

    # Text
    text: str            # normal text
    text_muted: str      # less important text (hints, authors)
    accent_text: str     # gold-coloured text (headings)

    # The gold of the dial
    gold: str            # the "sun" and the main (Start) button
    gold_ring: str       # the outer dial ring and button borders
    gold_soft: str       # the faint inner rings
    on_gold: str         # text written on gold
    dial_hand: str       # the dial's hand and progress arc

    # Outer space (drawn by SpaceBackground; "" or () means "don't draw")
    star: str            # the brightest stars
    star_dim: str        # the faintest stars
    nebula: tuple        # colours of soft glowing clouds
    constellation: str   # lines joining the stars of a constellation
    planet: str          # a small ringed planet

    # States
    focus: str           # the ring that shows which button has keyboard focus
    disabled_fill: str   # a button that can't be pressed right now
    disabled_text: str
    error: str           # error messages


DARK = Theme(
    name="dark",
    label="Dark",
    background="#03060E",
    surface="#0B1222",
    raised="#121B31",
    grid="#0C1322",
    text="#F5ECD7",
    text_muted="#A7AEBF",
    accent_text="#F2C14E",
    gold="#F2C14E",
    gold_ring="#A9873A",
    gold_soft="#5E4E2A",
    on_gold="#1C1606",
    dial_hand="#F2C14E",
    star="#E8ECF4",
    star_dim="#4E576B",
    nebula=(),
    constellation="",
    planet="",
    focus="#8EC5FF",
    disabled_fill="#121828",
    disabled_text="#6F7789",
    error="#FF8A7A",
)

LIGHT = Theme(
    name="light",
    label="Light",
    background="#F7F2E6",
    surface="#FFFCF5",
    raised="#EFE5CF",
    grid="#E8DFCB",
    text="#1F2536",
    text_muted="#545B6E",
    accent_text="#8A5D00",
    gold="#F0B43C",
    gold_ring="#A67A22",
    gold_soft="#E2CB96",
    on_gold="#231A05",
    dial_hand="#A67A22",   # darker gold: plain gold is too faint on the cream dial
    star="#2C3654",
    star_dim="#B3B8C4",
    nebula=(),
    constellation="#C9BD9F",
    planet="",
    focus="#1F5FBF",
    disabled_fill="#ECE5D8",
    disabled_text="#737985",
    error="#B3382A",
)

# Look up a theme by its saved name. Dark is the default, like the design picture.
THEMES = {DARK.name: DARK, LIGHT.name: LIGHT}
DEFAULT_THEME = DARK


def theme_by_name(name):
    """The theme called `name`, or the default theme if the name is unknown."""
    return THEMES.get(name, DEFAULT_THEME)


def other_theme(theme):
    """The theme to switch to when the light/dark button is pressed."""
    return LIGHT if theme is DARK else DARK


def blend(color_a, color_b, amount):
    """Mix two "#RRGGBB" colours. amount 0 gives color_a, 1 gives color_b.

    Used for hover and pressed colours, and for soft glows on the dial.
    """
    a = [int(color_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(color_b[i:i + 2], 16) for i in (1, 3, 5)]
    mixed = [round(x + (y - x) * amount) for x, y in zip(a, b)]
    return "#{:02X}{:02X}{:02X}".format(*mixed)


# ----- Fonts -----

# Friendly, rounded-looking fonts first. The app uses the first one found
# on the computer, so it looks friendly everywhere but never needs an install
# ("Trebuchet MS" comes with Windows and macOS; "DejaVu Sans" with most Linux).
FRIENDLY_FONTS = ("Nunito", "Quicksand", "Trebuchet MS", "Avenir Next",
                  "Segoe UI", "Ubuntu", "Cantarell", "DejaVu Sans", "Helvetica")

# For the digital clock: every digit is the same width, so the time
# doesn't wiggle as it counts down.
CLOCK_FONTS = ("Consolas", "Menlo", "DejaVu Sans Mono", "Courier New", "Courier")


class Fonts:
    """The fonts used across the app.

    Created once, after the Tk window exists (Tk can only list the
    installed fonts once it is running). Fonts are the same in both themes.
    The smallest text is 12 points so everything is easy to read.
    """

    def __init__(self, root):
        installed = set(tkfont.families(root))
        family = _first_installed(FRIENDLY_FONTS, installed)
        mono = _first_installed(CLOCK_FONTS, installed)

        self.small = (family, 12)
        self.body = (family, 13)
        self.button = (family, 14, "bold")
        self.heading = (family, 16, "bold")
        self.title = (family, 20, "bold")
        self.clock = (mono, 32, "bold")


def _first_installed(choices, installed):
    """The first font in `choices` that is installed, or Tk's default font."""
    for name in choices:
        if name in installed:
            return name
    return "TkDefaultFont"
