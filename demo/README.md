# Demo

The four places of the studio in Godot 4.7.2, and a measurement for your own graphics card.

1. Run `get_ready.bat` (Windows) or `./get_ready.sh` (Linux, macOS). It copies `../addons/objects` and `../objects` into this folder. Run it
   again whenever they change.
2. Open this folder in Godot 4.7.2. The first import takes about a minute; then the plugin imports the textures once more, for 3D.
3. Press F5.

The four places are the studio's own: `places.json` holds their walls, scenery, objects and cameras as `studio/js/scenes.js` has them. After a
change there, `node demo/from_studio.mjs` writes it again; the game's side needs no Node.

| Key | |
|---|---|
| 1 2 3 4 | room, front, lot, street |
| W A S D Q E, wheel, right button | fly, speed, look round |
| N | day, night |
| O | open and close all that moves |
| L | level: near, medium, far |
| C | the other camera |
| V | the next seed |
| H | the handles a player would drag |
| M | the measurement |

## Measuring

Open `measure.tscn` and press F6, or press M in any place. It sets out 5,000 objects, looks at them from three places for five seconds each,
builds six objects again and again, and shows the result. The same text is written to `measure.txt` in the project's user folder; the screen
says where. For numbers that count, run it outside the editor, at 1920 x 1080, with nothing else open:

```
Godot_v4.7.2-stable_win64.exe --path demo --fullscreen --resolution 1920x1080 res://measure.tscn -- quit
```

`objects=5000 each=10 seconds=5` after the `--` change what is measured: how many objects, how many of them are equal, and for how long.
