# four-tris

This is the source code for four-tris, an open source training tool for block-stacking games, built to allow you to quickly explore different situations and test different options and freely train in a Tetris-like environment.

## Linux support

The point of this fork is to support the screenshot tool on Linux via Wine.

#### Screenshot button

Works like on Windows: press it, select the board (no queue), and it gets imported.

Under Wine, four-tris hides itself and runs `fourtris-snap.py`, which opens your
desktop's region screenshot tool through the xdg-desktop-portal Screenshot API
(on GNOME: the normal drag-to-select screenshot UI; falls back to `gnome-screenshot -a`).
The selection is handed back through a `snap/` folder next to the exe.

- `fourtris-snap.py` must sit next to the exe and be executable.
- Needs `python3` with PyGObject (`python3-gi`), which most desktops ship.
- The copy your desktop saves to `~/Pictures/Screenshots` is deleted afterwards.
  Set `FOURTRIS_KEEP_SCREENSHOT=1` to keep it.
- On real Windows the original built-in selection overlay is still used.

#### Ctrl+V

If the clipboard doesn't contain a four-tris state, Ctrl+V loads the newest PNG in
`$FOURTRIS_SCREENSHOT_DIR` (default `$HOME/Pictures/Screenshots`). The screenshot
must be of the board only.

#### Building on Linux

Download the portable AutoIt3 zip from autoitscript.com, unzip it, then:

    wine install/Au3Check.exe Tetris.au3
    wine install/Aut2Exe/Aut2exe_x64.exe /in Tetris.au3 /out four-tris-linux-x64.exe /icon icon.ico /x64

## Creating custom Skins

You can add your own custom skins inside the `textures` folder.
All custom skins must follow these requirements:

- Must be a .png file.
- Must have a resolution of 300 x 30 or higher as long as it keeps the same aspect ratio.
- Must have a bit depth of 32 (transparency)

You can follow this template for the placement of each different 'piece' (ZLOSIJT) and 'ghost piece'
The last black square represents the color of an empty cell.

<img src="https://i.imgur.com/8GRRW6f.png" alt="template skin" width="300">

## Reporting issues, suggestions, feedback, bugs

1. Ask in `#bug-reports` / `#feature-requests` / `#questions` on the [Official Discord](https://discord.gg/UhbnyAzWfw) if you are not entirely sure if it's a bug etc.
2. Check if it's already reported or requested in the appropriate text channels.
3. If not, try to be descriptive and show how the bug occourred.

## Building

- You will need the latest version of [AutoIt3](https://www.autoitscript.com/site/)
- Run `git clone https://github.com/fiorescarlatto/four-tris.git`
- Run `Tetris.au3` with the script interpreter.

If you want to build the script into an executable file (.exe) you can do so by running the the AutoIt 'Compiler'.
A standalone up-to-date compiled version can be obtained from my discord server in `#current-version` as well as a showcase of some of the features coming with four-tris.

### Code

The application runs on a very simple loop using WinAPI calls to draw elements and textures to the screen.
The code is quite messy and hacky, but it has some logical structure to it.

If you want to add a new feature or in generally contribute I recommend to get in touch with me on [Discord](https://discord.gg/UhbnyAzWfw):

<a href="https://discord.gg/UhbnyAzWfw" target="_blank">
<img src="https://i.imgur.com/SoawBhW.png" alt="discord logo" width="50">
</a>

## License

    Copyright (C) 2020  github.com/fiorescarlatto

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <http://www.gnu.org/licenses/gpl.html>.
