import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phosphor import splash  # noqa: E402
from phosphor.apps import APPS, BY_ID, TOOLS  # noqa: E402
from phosphor.ui import _slide_at  # noqa: E402

SCREEN = (0, 0, 1920, 1040)


@pytest.mark.parametrize("app", [*APPS, TOOLS], ids=lambda a: a.id)
def test_every_frame_is_a_full_picture(app):
    for done in (None, 0.0, 0.4, 1.0):
        for f in range(200):
            rows = splash.frame(app, f, done)
            assert len(rows) == splash.GH and {len(r) for r in rows} == {splash.GW}
            assert set("".join(rows)) <= set(".#oegwd")
    assert len({tuple(splash.frame(app, f)) for f in range(60)}) > 5       # it moves


def test_each_app_has_its_own_animation():
    everything = [*APPS, TOOLS]
    assert {a.id for a in everything} <= set(splash.ANIMATIONS)
    assert len({tuple(splash.frame(a, 12)) for a in everything}) == len(everything)


def test_skull_stays_in_one_piece_and_blinks():
    count = BY_ID["count"]
    bone = [r.replace("e", ".").replace("g", ".") for r in count.icon]
    seen, heights = set(), set()
    for f in range(300):
        rows = splash.frame(count, f)
        top = next(i for i, r in enumerate(rows) if "#" in r)
        skull = [r[2:13] for r in rows[top:top + len(bone)]]
        assert [r.replace("e", ".").replace("g", ".") for r in skull] == bone, f
        seen.add("".join(rows).count("e"))
        heights.add(top)
    assert 0 in seen and "".join(count.icon).count("e") in seen and len(heights) == 3


def test_xp_letters_fill_with_the_download():
    def lit(done):
        return "".join(splash.frame(BY_ID["xp"], 26, done)).count("#")
    assert lit(0.0) == 0 < lit(0.3) < lit(0.7) < lit(1.0)


def test_loading_bar():
    assert sum(splash.bar(0, 0.0)) == 0 and all(splash.bar(0, 1.0)) and sum(splash.bar(9, 0.5)) == splash.BLOCKS // 2
    assert any(splash.bar(12, None)) and not all(splash.bar(12, None))


def test_card_goes_where_the_app_will_open():
    xp, watch = BY_ID["xp"], BY_ID["watch"]
    assert splash.place({"x": 700, "y": 12}, xp, 270, 80, 1.5) == (700, 12)
    assert splash.place({}, xp, 270, 80, 1.0) == (80, 80)                   # first run
    # Watch saves its size too, unscaled: the card sits in the middle of it
    big = {"x": 100, "y": 200, "width": 640, "height": 400}
    assert splash.place(big, watch, 270, 80, 1.0) == (285, 360)
    assert splash.place(big, watch, 270, 80, 1.5) == (495, 560)
    assert splash.place({"x": None, "y": None}, watch, 270, 80, 1.0) is None


def test_the_launchers_dots_fly_out_into_the_hub_picture():
    def lit(f):
        return sum(m != "." for row in splash.frame(TOOLS, f) for m in row)
    whole = sum(m != "." for row in TOOLS.icon for m in row)
    assert lit(0) == 12 and lit(splash.INTRO_FRAMES) == whole               # just the middle, then all of it
    rows = splash.frame(TOOLS, splash.INTRO_FRAMES)
    assert all((m != ".") == (rows[r + 2][c + 2] != ".") for r, row in enumerate(TOOLS.icon) for c, m in enumerate(row))


@pytest.mark.parametrize("hub", [(960, 520), (60, 60), (1890, 60), (1700, 980), (400, 1000)])
def test_the_launchers_card_puts_its_picture_on_the_hub(hub):
    w, h, pic = 270, 80, (38, 38)
    x, y, mirrored = splash.over_hub(hub, w, h, pic, SCREEN)
    assert 0 <= x <= 1920 - w and 0 <= y <= 1040 - h
    middle = x + (w - pic[0] if mirrored else pic[0])
    assert abs(middle - hub[0]) <= 8 and abs(y + pic[1] - hub[1]) <= 2 or hub[0] > 1880 or hub[1] > 995
    assert mirrored == (hub[0] > 1688)


def test_card_stays_on_screen():
    assert splash.keep_inside(1900, 1030, 270, 80, SCREEN) == (1650, 960)
    assert splash.keep_inside(-50, -10, 270, 80, SCREEN) == (0, 0)


def test_settings_are_read_safely(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    xp = BY_ID["xp"]
    assert splash.saved(xp) == {}                                           # never run
    (tmp_path / "PhosphorXP").mkdir()
    f = tmp_path / "PhosphorXP" / "config.json"
    f.write_text("{half a fi", encoding="utf-8")
    assert splash.saved(xp) == {}
    f.write_text(json.dumps({"x": 5, "theme": "amber"}), encoding="utf-8")
    assert splash.saved(xp) == {"x": 5, "theme": "amber"}


def test_slide_starts_inside_and_ends_in_place():
    for n in (1, 4, 6):
        for i in range(n):
            steps = [_slide_at(t / 50, i, n) for t in range(51)]
            assert steps[0] == 0.0 and steps[-1] == pytest.approx(1.0) and steps == sorted(steps)
