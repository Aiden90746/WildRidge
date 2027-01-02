# Handoff: Wild Ridge (2 January 2027)

Give this file to Claude in the new account. First say: "Read handoff/1-wild-ridge.md and README.md, then wait for my next wish."

## What it is
A realistic hunting and fishing game in the browser, for phone and computer.
- Folder: `~/Games/WildRidge`, branch `faster-cabin`. Everything is saved (committed) there.
- Online: https://wildridge.187-127-97-72.sslip.io
- `README.md` explains every part of the game and the names in the code. Read only the part you need.
- One file, `index.html` (three.js, no build step), plus `assets/` and `tools/`.
- GitHub (`origin`) is older than this folder. Nothing is pushed there unless Aiden asks.

## Newest work, all online
- Big Monster Hunt: 20+ minutes, alone or together, jump scares that can be turned off.
- Fishing: 20 waters, towns and cities, people to talk to, ice bucket and ship tank, 360 degree fish battles, three small games on land.
- Made in Blender: Bigfoot, the Werewolf (`tools/monsters.py`), the town people and the hunting friends (`tools/people.py`), the scenery of the fishing waters (`tools/scenery.py`).
- Smoother: no stop at the start of a hunt or a battle.
- Picture tutorials for all games.

## Rules (from Dad, always)
1. Never touch ALICE on the server. The full list is in the skill `game-center-rules` (`~/.claude/skills/game-center-rules`). Read it before any work.
2. Every commit publishes the game at once. So test first, commit with exact file names, never `git add -A`. The commit must print "Deployed" and "ALICE OK". If it prints a WARNING about ALICE, stop and tell Dad.
3. Kid friendly, no blood, original, free, no real money, no chat with strangers, no personal data.
4. A change on the server needs Dad's yes first. The rooms are approved for up to 4 players.
5. The SSH key and passwords are never copied, shown or put in a file. Dad sets up a new computer.

## How to work on it
- Start: `python3 server.py 8466` in the folder, then open http://localhost:8466
- On localhost there are test helpers: `window.T` (game) and `window.S` (sea and towns). `T.stepq(1, 1/60)` plus `T.draw()` make one step and one picture.
- There is no node on this Mac. Loading the page is the check for mistakes. Names at the top level of `index.html` clash easily, so search before you add one.
- Blender is not in this folder. It is `~/Games/Coach/tools/Blender.app/Contents/MacOS/Blender`.
- Aiden wants: realistic, sharp (no blur), beautiful places, smooth on a phone. Short and easy English.

## Open points
- 5 players in a fishing room: needs Dad's yes, then change `SEA_MAX` in `index.html`.
- Not tested on a real phone: the new monsters, the new people and the smoothness.
- Not tested with two real devices: Bigfoot and the Werewolf in a room, the new people in a fishing room.
- Not tested on a real phone or with two real devices: the new bodies of Sam, Jake, Tom, Ben and Leo.
