# Phosphor Tools

A small round launcher for the Phosphor apps, with the same CRT look and 18 color palettes.
It sits on top of everything as one little circle. Click it and the apps fan out around it.

<p align="center">
  <a href="docs/demo.mp4"><img src="docs/demo.gif" width="800" alt="Demo of Phosphor Tools: the circle opens a menu of apps, and a click installs, starts or hides one"></a>
  <br>
  <a href="docs/demo.mp4">Watch it in full quality</a>
</p>

| App | What it is |
|---|---|
| **[Phosphor XP](https://github.com/Codedheart/PhosphorXP)** | EXP / hour overlay |
| **[Phosphor Count](https://github.com/Codedheart/PhosphorCount)** | Boss respawn timers |
| **[Phosphor Loot](https://github.com/Codedheart/PhosphorLoot)** (beta) | Kill, drop and meso counter |
| **[PhosphorWatch](https://github.com/Codedheart/PhosphorWatch)** | Twitch, YouTube, Netflix, Hulu and Plex in a window |

All five in one video:

<p align="center">
  <a href="docs/suite.mp4"><img src="docs/suite.png" width="800" alt="Watch the full tour of Phosphor Tools, XP, Count, Loot and Watch (2 minutes 20 seconds)"></a>
</p>

## Download (no Python needed)

**[⬇ Download the latest version](../../releases/latest)**, then grab **`PhosphorTools-windows.zip`**
under *Assets*. Right-click it, **Extract All…**, move the `PhosphorTools` folder somewhere of your
own (Documents or the Desktop), and double-click **`PhosphorTools.exe`**. If Windows says
"Windows protected your PC", click **More info**, then **Run anyway**.

You don't need to download the apps separately: the launcher installs them.

## At a glance

<p align="center">
  <a href="docs/infographic.png"><img src="docs/infographic.png" width="640" alt="What the dots and arrows on the Phosphor Tools circles mean, how to use the menu, and how updates work. The same information is written out below."></a>
</p>

## Using it

| | |
|---|---|
| Click the circle | Open / close the app menu. It opens away from the screen edges: in the bottom-right corner it fans up and to the left, and so on |
| Click an app | **Not installed:** downloads and installs it (a ring fills as it downloads), then starts it. **Closed:** starts it. **Running:** hides it. **Hidden:** shows it again |
| Hover an app | Its name, what it is, and what a click will do |
| Drag the circle | Move it anywhere (it remembers where) |
| Right-click the circle | Apps (install / reinstall, open the apps folder), opacity, color palette, start with Windows, updates, exit |

- While an app is starting, a small loading card shows where its window is about to open, in that
  app's own colors: XP's letters fill up, Count's skull wakes up, Watch tunes in through static and
  coins drop into Loot's bag. (The launcher has one too: its dots fly out into place, right where the
  circle is.) It says whether it's checking for updates, downloading or starting,
  and clicks go straight through it.
- The menu folds away by itself a moment after the mouse leaves it.
- A filled dot under an app means it's running; a hollow dot means it's running but hidden.
- Hiding an app doesn't close it: timers keep counting, streams keep playing. **Exit** on the
  launcher shows any hidden apps again (it never leaves them stuck invisible), and the apps keep running.
- Apps started some other way (e.g. from their own zip folder) are recognised and can be hidden too.
- Apps are installed in `%LOCALAPPDATA%\PhosphorTools\apps`, a folder that always belongs to you.
- **The launcher keeps them updated.** Once an hour it checks each app on GitHub. If a newer
  version is out and the app is closed, it installs it right then. If the app is running, the
  app's hover says so and the update goes in as soon as you close it, so nothing you're in the
  middle of is interrupted. Clicking an app to start it also makes sure it's on the latest version
  first. Turn this off with right-click > **Keep apps updated**. **Reinstall** in the menu fetches
  the latest version if one ever gets stuck.
- The launcher updates itself the same way the apps do (right-click > **Check for updates**).

Settings are in `%APPDATA%\PhosphorTools\config.json`.

## Adding another app

Add one entry to `APPS` in [`phosphor/apps.py`](phosphor/apps.py): its name, GitHub repo, release zip
name, `.exe` name, a pixel icon and its `%APPDATA%` settings folder (so the loading card knows where
it opens). It gets a simple loading animation; for one of its own, add it to `ANIMATIONS` in
[`phosphor/splash.py`](phosphor/splash.py). The app's releases need the same layout as the others
(`<Name>-windows.zip` containing `<Name>/<Name>.exe`). The radial menu makes room automatically.

## Run from source / build

Needs Python 3.10+ (standard library only). Double-click **`run.bat`**. To make the no-Python zip,
push a tag like `v1.0` (GitHub builds and publishes it) or run **`build.bat`**.

Tests: `python -m pytest -q tests`

## Credits

VT323 font by Peter Hull, SIL Open Font License (downloaded at build time).
