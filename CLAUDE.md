# Kerbline: how to work on it

**Before changing anything, run `git pull`.** This game is edited from more than one place (Claude Code on the PC, and Claude chat).
Starting from an older copy and pushing it over the top removes other work. That happened once; if `git push` is refused, pull and merge, never force.

- `src/game.html` is the game: edit this. `src/models*.js` hold the Blender models: `models-era.js` (Grand Prix cars) comes from `models/era.py`, `models-props.js` from `models/props.py` (`pip install bpy`, then run the script). `models.js` comes from `cars.py`, `scenery.py` and `parts.py`, which are only on the PC: please add them to `models/`. `src/sw.js` keeps the offline copy.
- `index.html`, `game.js`, `three.js`, `models.bin` and `sw.js` in the main folder are **built**. Never edit them by hand.
- Build after every change (this also sets the new version number, so open games update):
  `npm i esbuild terser@5 clean-css@5 three@0.128.0 fflate` once, then `node build.mjs`.
- `KB_SINGLE="Kerbline offline.html" node build.mjs` also makes a one-file copy for a computer with no internet.
- Test the built files, not only the source, in a phone-sized window as well. Phone comes first.
- Must keep working: no internet, the Offline label, old saves, touch, controller and wheel.
- Designs are original. No real car makers and nothing copied from other games. Nordschleife data is non-commercial (see DATA-CREDITS.md).
