"""The apps the launcher knows about.

To add an app: append an AppSpec below. It needs a GitHub repo whose releases carry
<Name>-windows.zip with <Name>/<Name>.exe inside (the layout every Phosphor app's build uses),
and a pixel icon, 11 or 12 wide and 9 or 10 tall: '#' = palette colour, 'o' = the same colour in shade,
'e' = glowing red, 'g' = the glow around it, '.' = empty. Nothing else in the launcher changes:
the radial menu makes room for however many apps there are.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AppSpec:
    id: str            # short, stable: used for its install folder and in config.json
    name: str          # shown in the launcher
    repo: str          # GitHub "owner/repo" to install from
    asset: str         # release zip name
    exe: str           # program inside the zip
    icon: tuple        # pixel art, see above
    blurb: str = ""    # one line, shown on hover
    data: str = ""     # its settings folder in %APPDATA%: where it will open, and its palette
    sized: bool = False    # its settings hold a window size as well, all in unscaled pixels


_XP_ICON = (".##.##.####.",          # "XP": EXP per hour (blank left column: the P is light on
            # its right, so this half-pixel nudge makes it look centred)
            ".##.##.##.##",
            ".##.##.##.##",
            "..###..##.##",
            "..###..####.",
            "..###..##...",
            ".##.##.##...",
            ".##.##.##...",
            ".##.##.##...")

_COUNT_ICON = ("..#######..",          # skull with glowing eyes: boss timers
               ".#########.",
               "###########",
               "#.ee###ee.#",
               "#.eeg#gee.#",
               "##gg.#.gg##",
               ".####.####.",
               "...#####...",
               "...#.#.#...")

_WATCH_ICON = (".#########.",          # screen with a play button: stream viewer
               "##.......#o",
               "#..##.....o",
               "#..####...o",
               "#..######.o",
               "#..##oo...o",
               "#..oo.....o",
               "##.......oo",
               ".ooooooooo.",
               "...#####...")

_LOOT_ICON = ("...##.##...",          # round, tied loot bag with a coin: kills & drops
              "....ooo....",
              "..######o..",
              ".########o.",
              "#####.###oo",
              "####...##oo",
              "#####.###oo",
              "########ooo",
              ".#####oooo.",
              "..ooooooo..")

APPS: list[AppSpec] = [
    AppSpec("xp", "Phosphor XP", "Codedheart/PhosphorXP", "PhosphorXP-windows.zip", "PhosphorXP.exe",
            _XP_ICON, "EXP / hour overlay", "PhosphorXP"),
    AppSpec("count", "Phosphor Count", "Codedheart/PhosphorCount", "PhosphorCount-windows.zip",
            "PhosphorCount.exe", _COUNT_ICON, "Boss respawn timers", "PhosphorCount"),
    AppSpec("watch", "PhosphorWatch", "Codedheart/PhosphorWatch", "PhosphorWatch-windows.zip",
            "PhosphorWatch.exe", _WATCH_ICON, "Twitch stream viewer", "PhosphorWatch", sized=True),
    AppSpec("loot", "Phosphor Loot", "Codedheart/PhosphorLoot", "PhosphorLoot-windows.zip",
            "PhosphorLoot.exe", _LOOT_ICON, "Kills & drops counter (beta)", "PhosphorLoot"),
]

# the launcher itself: a ring of dots around a centre one. Not in APPS: it's the hub in the middle.
TOOLS = AppSpec("tools", "Phosphor Tools", "Codedheart/PhosphorTools", "PhosphorTools-windows.zip",
                "PhosphorTools.exe", ("....##....",
                                      ".##.#o.##.",
                                      ".#o....#o.",
                                      "....##....",
                                      "##.####.##",
                                      "#o.###o.#o",
                                      "....oo....",
                                      ".##....##.",
                                      ".#o.##.#o.",
                                      "....#o...."), "", "PhosphorTools")

BY_ID = {a.id: a for a in APPS}
