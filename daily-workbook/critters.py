"""The little guys, as the rest of the workbook asks for them.

The characters themselves live in cast.py (poseable: poses, faces, things to wear,
effects) and their scenes in stage.py. This keeps the short names the pages use.

    critter("frog", 60)              the frog standing, 60 px tall
    scene("frog", "pencil", 90)      the frog holding a prop up
    NAMES, PROPS
"""
from cast import INK, NAMES, critter, figure, scene, svg  # noqa: F401
from props import PROPS  # noqa: F401
