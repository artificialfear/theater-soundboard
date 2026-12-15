# Theater soundboard: handoff notes

A tap-to-play booth soundboard Mat made for his school's theater show (Looking Glass Land, fall 2026). It works offline
on iPads once opened online. Static site on GitHub Pages, no npm.

## Files
- `app.html`: the board (HTML/CSS/JS). **Edit this, not index.html.**
- `build.py`: wraps app.html into `index.html` (adds the page head, manifest and iPad full-screen tags). Run
  `python3 build.py` after every change to app.html, then commit both.
- `cues.js`: the SHOW FILE. `cues` = scripted cues in the order GO fires them; `extras` = the grid of repeatable
  sounds. Every field (file, volume, fadeIn/fadeOut, loop, retrigger, key, fade/stop actions, passcode hash, wallpaper)
  is explained in the comment at its top. A new show = a new cues.js + new sounds.
- `sounds/`: the audio (.mp3/.m4a/.wav; never .ogg: iPads won't play it). `SOUND-LIST.txt` = which file each cue uses.
- `sw.js`: offline cache (`soundboard-v1`). `manifest.json`, `icon.png`, `images/` (optional wallpaper).
- `README.txt`: the operator's setup steps.

## Conventions
- Changes made in Edit mode on a device stay on that device until "Export show file" is pasted over cues.js.
- The Edit passcode is stored only as a hash in cues.js.
- After changing cues or sounds: push, open the board online on each device, reload once ("Saved for offline").
- Sound files came from Mat; don't commit copyrighted music without his say-so.

## Tests
`python3 tests/smoke.py` (Playwright): runs the real show file start to finish, loops, Stop all, keyboard, passcode, offline play, iPad sizes.
Run it after changing cues.js or adding sounds.
