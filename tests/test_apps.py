import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phosphor.apps import APPS  # noqa: E402


def test_icons_fit_their_buttons():
    for app in APPS:
        assert 9 <= len(app.icon) <= 10, app.id
        assert len({len(row) for row in app.icon}) == 1 and 11 <= len(app.icon[0]) <= 12, app.id
        assert set("".join(app.icon)) <= set("#oeg."), app.id


def test_icons_look_centred():
    # each icon's weight, not just its edges, sits near the middle of its button
    for app in APPS:
        xs = [x + 0.5 for row in app.icon for x, c in enumerate(row) if c != "."]
        assert abs(sum(xs) / len(xs) - len(app.icon[0]) / 2) <= 0.4, app.id


def test_icons_are_all_different():
    assert len({app.icon for app in APPS}) == len(APPS)
