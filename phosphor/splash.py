"""The little loading card shown while an app starts, where that app is about to open.

An app takes a few seconds to appear (checking for updates, unpacking, starting) and can't draw
anything itself until then, so the launcher does it. The card uses the app's own saved position and
colour palette, and each app has its own animation:

    XP     the letters fill up from the bottom like an EXP bar, with sparks rising off them
    Count  the skull's eyes light up, then it bobs and blinks
    Watch  the screen shows static, then the play button tunes in
    Loot   coins drop into the bag, which squashes a little at each one
    Tools  the launcher's own: the dots fly out of the middle into their ring. Its card is placed so
           the picture sits right on the hub, which is there when the card fades away

The pictures are pixel art in the same marks as apps.py ('#' colour, 'o' shade, 'e' red, 'g' red
glow) plus 'w' highlight and 'd' dim. Everything above class Splash is plain Python (no Tk).
"""
from __future__ import annotations

import json
import math
import os
import random
import tkinter as tk
from pathlib import Path

from . import themes, winapi
from .apps import AppSpec
from .procs import VISIBLE

GW, GH = 15, 15               # animation grid, in art pixels
FPS_MS = 40
LOOK_EVERY = 4                # frames between checks for the app's window
GIVE_UP_SEC = 30.0            # after starting it: no window by then means something's wrong
FADE_FRAMES = 6
INTRO_FRAMES = 32             # how long the launcher's own card stays: one time through
BLOCKS = 16                   # segments in the loading bar
_BLINK = (1, 2, 3, 3, 2)      # how far shut the skull's eyes are, frame by frame (3 = dark)


# ---------------------------------------------------------------- animations
def _blank() -> list[list[str]]:
    return [["."] * GW for _ in range(GH)]


def _put(grid, art, x: int, y: int, only: str | None = None) -> None:
    for r, row in enumerate(art):
        for c, m in enumerate(row):
            if m != "." and (only is None or m in only) and 0 <= y + r < GH and 0 <= x + c < GW:
                grid[y + r][x + c] = m


def _xp(icon, f: int, done: float | None) -> list[list[str]]:
    g = _blank()
    h, x, y = len(icon), 1, 4
    cycle = 40
    k = f % cycle
    level = done * h if done is not None else min(h, k * h / 28)        # rows filled so far
    for r, row in enumerate(icon):
        from_bottom = h - r
        for c, m in enumerate(row):
            if m == "." or x + c >= GW:
                continue
            lit = from_bottom <= level
            edge = lit and from_bottom > level - 1 and level < h
            flash = done is None and 28 <= k < 33
            g[y + r][x + c] = "w" if edge or flash else "#" if lit else "d"
    for i in range(3):                                                   # sparks
        t = (f + i * 9) % 27
        sx, sy = (3, 8, 12)[i], y - 1 - t // 4
        if t < 16 and 0 <= sy < GH:
            g[sy][sx] = "w" if t < 8 else "d"
    return g


def _count(icon, f: int, done: float | None) -> list[list[str]]:
    g = _blank()
    y = 3 + round(1.2 * math.sin(f * math.tau / 36))                     # a slow bob, all in one piece
    _put(g, icon, 2, y)
    k = f % 75
    lid = next((_BLINK[k - at] for at in (30, 62, 68) if 0 <= k - at < len(_BLINK)), 0)    # once, then twice
    if f < 9:                                                            # first of all, they light up
        lid = 3 if f < 4 else 0
    for r in range(GH):
        for c in range(GW):
            if g[r][c] in "eg":
                row = r - y - 3                                          # 0-2, down the eye socket
                if lid == 3 or (lid == 1 and row == 0) or (lid == 2 and row != 1):
                    g[r][c] = "."
                elif lid == 2 or f < 9:
                    g[r][c] = "g"
    return g


def _watch(icon, f: int, done: float | None) -> list[list[str]]:
    g = _blank()
    x, y, k = 2, 2, f % 50
    _put(g, icon, x, y)
    rnd = random.Random(f // 2)
    for r in range(1, 8):                                                # inside the frame
        for c in range(2 if r in (1, 7) else 1, 9 if r in (1, 7) else 10):
            if k < 22:                                                   # static
                g[y + r][x + c] = rnd.choice("..ddo#")
            elif k < 28 and (r + k) % 3 == 0:                            # tuning in
                g[y + r][x + c] = "d"
            elif icon[r][c] == "." and r == 1 + (k - 28) // 3 % 9:       # a line rolling down the picture
                g[y + r][x + c] = "d"
    return g


def _loot(icon, f: int, done: float | None) -> list[list[str]]:
    g = _blank()
    k = f % 16
    x, floor = 2, GH - 1
    if k in (10, 11):                                                    # squashed by the coin that just landed
        bag = [r for i, r in enumerate(icon) if i != 3]
    else:
        bag = list(icon)
    y = floor - len(bag)
    if k < 10:
        cy = -3 + k * (y + 2) // 9                                       # a coin, falling behind the knot
        cx = GW // 2 + ((f // 16) % 3 - 1) * max(0, 3 - k // 3)
        coin = [".w.", "www", ".w."] if (k // 2) % 2 == 0 else [".w.", ".w.", ".w."]     # spinning
        _put(g, coin, cx - 1, cy)
    _put(g, bag, x, y)
    if 10 <= k < 14:
        for sx, sy in ((3, y - 1), (11, y - 1), (1, y + 1), (13, y + 1)):
            if 0 <= sy < GH:
                g[sy][sx] = "w" if k < 12 else "d"
    return g


_RING = ((4, 0), (7, 1), (8, 4), (7, 7), (4, 8), (1, 7), (0, 4), (1, 1))      # the hub's dots, clockwise


def _tools(icon, f: int, done: float | None) -> list[list[str]]:
    g = _blank()
    for i, (x, y) in enumerate(_RING):
        k = (f - 4 - 2 * i) / 6                                          # each leaves just after the last
        if k <= 0:
            continue
        if k < 1:
            k = 1 - (1 - k) ** 2
            _put(g, ("ww", "ww"), 2 + round(4 + (x - 4) * k), 2 + round(4 + (y - 4) * k))
            continue
        dot = [row[x:x + 2] for row in icon[y:y + 2]]
        lit = 24 <= f < 28 or (f >= 28 and f // 2 % len(_RING) == i)     # all home: a flash, then a light goes round
        _put(g, ("ww", "ww") if lit else dot, 2 + x, 2 + y)
    middle = [row[3:7] for row in icon[3:7]]
    _put(g, [r.replace("#", "d").replace("o", "d") for r in middle] if f < 3 else middle, 5, 5)
    return g


def _plain(icon, f: int, done: float | None) -> list[list[str]]:
    """For an app without an animation of its own: its icon, with a highlight sweeping across."""
    g = _blank()
    _put(g, icon, (GW - len(icon[0])) // 2, (GH - len(icon)) // 2)
    for r in range(GH):
        c = f % 30 - r // 2
        if 0 <= c < GW and g[r][c] in "#o":
            g[r][c] = "w"
    return g


ANIMATIONS = {"xp": _xp, "count": _count, "watch": _watch, "loot": _loot, "tools": _tools}


def frame(app: AppSpec, f: int, done: float | None = None) -> list[str]:
    """Picture number f of the app's animation. done: 0..1 while downloading, else None."""
    return ["".join(r) for r in ANIMATIONS.get(app.id, _plain)(app.icon, f, done)]


def bar(f: int, done: float | None) -> list[bool]:
    """Which blocks of the loading bar are lit: how far along, or a short run going round."""
    if done is not None:
        return [i < round(done * BLOCKS) for i in range(BLOCKS)]
    head = f // 2 % (BLOCKS + 5)
    return [head - 5 < i <= head for i in range(BLOCKS)]


# --------------------------------------------------------------------- place
def saved(app: AppSpec) -> dict:
    """The app's own settings ({} if it has never run)."""
    base = Path(os.environ.get("APPDATA") or Path.home())
    try:
        got = json.loads((base / app.data / "config.json").read_text(encoding="utf-8"))
        return got if isinstance(got, dict) else {}
    except (OSError, ValueError):
        return {}


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def place(cfg: dict, app: AppSpec, w: int, h: int, scale: float) -> tuple[int, int] | None:
    """Top left corner for a w x h card where the app will open; None = nobody knows (centre it)."""
    x, y = cfg.get("x"), cfg.get("y")
    if app.sized:                                    # it saves a size too, in unscaled pixels: centre on it
        if not (_num(x) and _num(y)):
            return None
        aw, ah = cfg.get("width"), cfg.get("height")
        aw, ah = (aw, ah) if _num(aw) and _num(ah) else (640, 400)
        return round((x + aw / 2) * scale - w / 2), round((y + ah / 2) * scale - h / 2)
    return (int(x) if _num(x) else 80), (int(y) if _num(y) else 80)      # 80, 80: the overlays' first-run spot


def over_hub(hub: tuple[int, int], w: int, h: int, pic: tuple[int, int], area) -> tuple[int, int, bool]:
    """Where the launcher's own card goes: its picture's middle, ``pic`` in from the top left, right on
    the hub. Returns (x, y, mirrored); mirrored = picture on the right, when there's no room that way."""
    mirrored = hub[0] - pic[0] + w > area[2]
    x = hub[0] - (w - pic[0] if mirrored else pic[0])
    return (*keep_inside(x, hub[1] - pic[1], w, h, area), mirrored)


def keep_inside(x: int, y: int, w: int, h: int, area) -> tuple[int, int]:
    l, t, r, b = area
    return max(l, min(x, r - w)), max(t, min(y, b - h))


# ---------------------------------------------------------------------- card
class Splash:
    def __init__(self, ui, app: AppSpec, at: tuple[int, int] | None = None) -> None:
        """at: a point to centre the picture on (the hub), instead of the app's saved position."""
        self.ui, self.app = ui, app
        self.f = 0
        self.started: float | None = None            # when the program itself was started
        self.fading = 0
        self.alive = True
        cfg = {} if at else saved(app)
        self.th = themes.THEMES.get(str(cfg.get("theme")), ui.th)
        p = self.p = ui.px * 2                       # one art pixel
        lh1, lh2 = ui.f_mid.metrics("linespace"), ui.f_small.metrics("linespace")
        pad = 5 * ui.px
        text_w = max(ui.f_mid.measure(app.name.upper()), ui.f_small.measure("CHECKING FOR UPDATES"))
        self.bw = max(2 * ui.px, text_w // BLOCKS - ui.px)                 # bar block width
        text_w = max(text_w, BLOCKS * (self.bw + ui.px))
        art_w, art_h = GW * p, GH * p
        self.w, self.h = pad + art_w + 2 * pad + text_w + 2 * pad, art_h + 2 * pad
        self.ax, self.ay, self.tx = pad, pad, pad + art_w + 2 * pad
        bar_h = 3 * ui.px
        self.ty = (self.h - (lh1 + lh2 + 3 * ui.px + bar_h)) // 2
        self.sy, self.by, self.bar_h = self.ty + lh1, self.ty + lh1 + lh2 + 3 * ui.px, bar_h

        scale = ui.root.winfo_fpixels("1i") / 96.0
        spot = None if at else place(cfg, app, self.w, self.h, scale)
        if at:
            mid = pad + 7 * p                        # the hub picture is 10 wide, 2 in from the edge
            *spot, mirrored = over_hub(at, self.w, self.h, (mid, mid), winapi.monitor_area(*at) or ui._area())
            if mirrored:
                self.ax, self.tx = self.w - 2 * mid + pad, 2 * pad
        elif spot is None:
            l, t, r, b = ui._area()
            spot = (l + r - self.w) // 2, (t + b - self.h) // 2
        else:
            area = winapi.monitor_area(spot[0] + self.w // 2, spot[1] + self.h // 2) or ui._area()
            spot = keep_inside(*spot, self.w, self.h, area)
        th = self.th
        self.win = w = tk.Toplevel(ui.root, bg=th["bg"])
        w.withdraw()
        w.overrideredirect(True)
        w.attributes("-topmost", True)
        self.alpha = min(0.95, max(0.5, float(ui.cfg["opacity"])))
        w.attributes("-alpha", self.alpha)
        w.geometry(f"{self.w}x{self.h}+{spot[0]}+{spot[1]}")
        self.c = c = tk.Canvas(w, width=self.w, height=self.h, bg=th["bg"], highlightthickness=0, bd=0)
        c.pack()
        c.create_rectangle(0, 0, self.w - 1, self.h - 1, outline=th["dim"])
        c.create_rectangle(2, 2, self.w - 3, self.h - 3, outline=th["glow"])
        c.create_text(self.tx, self.ty, text=app.name.upper(), font=ui.f_mid, fill=th["fg"], anchor="nw")
        self.status = c.create_text(self.tx, self.sy, text="", font=ui.f_small, fill=th["mid"], anchor="nw")
        self.blocks = []
        for i in range(BLOCKS):
            bx = self.tx + i * (self.bw + ui.px)
            self.blocks.append(c.create_rectangle(bx, self.by, bx + self.bw, self.by + bar_h, width=0, fill=th["glow"]))
        for y in range(0, self.h, 3):
            c.create_line(0, y, self.w, y, fill=th["scan"], stipple="" if winapi.IS_WIN else "gray50", tags=("scan",))
        self._draw()
        w.deiconify()
        w.update_idletasks()
        winapi.set_overlay_styles(w.winfo_id(), False, click_through=True)     # it never gets in the game's way
        w.attributes("-alpha", self.alpha)
        self._job = w.after(FPS_MS, self._tick)

    def _draw(self) -> None:
        ui, c, th = self.ui, self.c, self.th
        text, done = ui.launch_stage(self.app)
        mix = ui.mix
        shades = {"#": th["fg"], "o": mix(th["fg"], th["bg"], 0.62), "e": th["late"],
                  "g": mix(th["late"], th["bg"], 0.45), "w": th["warn"], "d": th["dim"]}
        c.delete("art")
        p = self.p
        for r, row in enumerate(frame(self.app, self.f, done)):
            s = 0
            while s < GW:                            # one rectangle per run of the same colour
                e = s
                while e < GW and row[e] == row[s]:
                    e += 1
                if row[s] != ".":
                    c.create_rectangle(self.ax + s * p, self.ay + r * p, self.ax + e * p, self.ay + (r + 1) * p,
                                       width=0, fill=shades[row[s]], tags=("art",))
                s = e
        c.itemconfigure(self.status, text=text)
        for item, lit in zip(self.blocks, bar(self.f, done)):
            c.itemconfigure(item, fill=th["fg"] if lit else th["glow"])
        c.tag_raise("scan")

    def _tick(self) -> None:
        if not self.alive:
            return
        self.f += 1
        if self.fading:                              # the app is up: get out of its way
            self.fading += 1
            if self.fading > FADE_FRAMES:
                self.close()
                return
            self.win.attributes("-alpha", self.alpha * (1 - self.fading / (FADE_FRAMES + 1)))
        elif self.f % LOOK_EVERY == 0:
            state = self.ui.look(self.app)
            if state == VISIBLE:
                self.fading = 1
            elif self.started is not None and self.ui.now() - self.started > GIVE_UP_SEC:
                self.close()
                self.ui.never_opened(self.app)
                return
        self._draw()
        self._job = self.win.after(FPS_MS, self._tick)

    def close(self) -> None:
        if not self.alive:
            return
        self.alive = False
        try:
            self.win.after_cancel(self._job)
        except Exception:
            pass
        if self.win.winfo_exists():
            self.win.destroy()
        self.ui.splashes.pop(self.app.id, None)
