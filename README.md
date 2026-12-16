# Wild Ridge
Realistic first-person hunting game in the browser. Three guns, three hunts, animals with their own behaviour. Works on phone and computer.

## Play
`python3 -m http.server 8466` in this folder, then open http://localhost:8466

| | Computer | Phone |
|---|---|---|
| Walk, run | WASD, Shift | left stick, push right up to run |
| Look | just move the mouse, no holding (near an edge it keeps turning), or arrow keys | drag anywhere on the right |
| Shoot | left button or Space | bullet button (drag on it to keep aiming) |
| Aim, scope | right button, or E | target button |
| Change gun | 1 2 3, Q or wheel | tap a gun |
| Reload, crouch | R, C | round arrow, down arrows |
| Pause | P or Esc | menu button |

## Guns
- **Rifle:** 30 rounds, keeps firing while you hold, red dot sight.
- **Pistol:** 12 rounds, one shot per press, quick reload, you walk faster, double points. Short range.
- **Sniper:** 5 rounds, bolt action, 7x scope with distance. Very strong, very inaccurate without the scope.

## Hunts
1. **Golden Valley:** 2 stags, 3 boars, 3 geese.
2. **Misty Woods:** 3 boars, 6 wolves in packs.
3. **First Snow:** 2 stags, 4 wolves, and the Black Alpha.

Finish a hunt to open the next. Does (no antlers) cost 100 points. Head and heart shots, distance and spare time give more. Animals hear running and shots; crouch to sneak. Stags run, boars charge, wolves circle and lunge, geese fly in a V. Kid friendly: no blood, animals just lie down.

## Change things
Look for `TWEAK ME` near the top of the script in `index.html`: walking speed, hearts, aim help, how well animals hear, amount of grass, every gun and every hunt. Looks of the three places: `LOOKS`. Animals: `KIND`.

## How it is made
- One `index.html` with three.js (from jsDelivr, needs internet). No build step.
- `assets/`: photo textures, plant cut-outs and animals. Made with AI picture and 3D tools on free promo credit; guns and hands are built by code; all sounds are made by code.
- `tools/bake-animals.py` turns `tools/animal-src/*.glb` into animals with a moving skeleton. `tools/cut-out.py` removes the pink background from plant photos. `tools/tile.sh` makes a photo repeat without edges.
- Speed: light and shadow are painted once per hunt; sharpness goes up and down by itself to stay near 60 fps. Advanced > Graphics can fix it.
- Address switches: `?fps` shows speed, `?q=high` or `?q=med` sets graphics. On localhost, `window.T` has test helpers.
- Saves: only in the browser (`wr_...` in localStorage).

## Put it online
`./deploy.sh` (not run yet; only after Aiden and Dad say yes). Undo: `./deploy.sh rollback`.
