# Handoff: Coach, the gym app (2 January 2027)

Give this file to Claude in the new account. First say: "Read this file, then wait for my next wish."

## What it is
A Mac app with a 3D anime coach named Vita. She shows gym exercises, explains them (muscles, steps, breathing, common mistake, easier and harder version), trains with you, talks with a human voice, reminds you, and can stand on the desktop. She has a wardrobe with many clothes, and you can design your own.
It is **not** in the Game Center, **not** online and **not** in git.

## Where it is
`/Users/admin/Library/Application Support/Claude/scratch-workspaces/08733225-0eab-4347-8316-baeb4624d1de/e9a6ba92-c978-417f-9d0d-37bdd98f42de/scratch-2026-12-31-ff8457`

**Important:** this is a work folder of one chat. Copy it to a safe place, such as `~/Games/Coach`, before that chat is deleted.

| Part | What | Size |
|---|---|---|
| `main.swift` | the Mac app: window, voice, reminders, keys | small |
| `web/` | everything you see (`app.js` screens, `coach.js` body, `moves.js` exercises, `guide.js` explanations, `wardrobe.js` and `tailor.js` clothes, `talk.js` chat) | 38 MB |
| `voice/` | the voice that works without internet | 177 MB |
| `build.sh`, `Coach.icns` | makes `Coach.app` | small |
| `Coach.app` | the finished app | 216 MB |
| `design/` | a try at a new Vita in Blender, stopped | 103 MB |
| `tools/` | Blender (Wild Ridge uses it too), node, a guide | 1.2 GB |

## How to change it
1. Change files in `web/` or `main.swift`.
2. Quit Coach, run `./build.sh`, open `Coach.app`.
3. Quick look without building: `python3 -m http.server 8791 --bind 127.0.0.1 --directory web`, then http://localhost:8791

## Newest state
- The look is anime again. Aiden tried a realistic look and a new Blender Vita, then said "just stay anime".
- Vita is the only coach. Ren (the male coach) is hidden, his files are still there.
- The first-start screen was not checked after that change.

## Rules
- Keys for Claude and ElevenLabs are only in the Mac keychain. They do not move with the folder. An adult puts them in again in Settings. Never write a key in a file or a chat.
- Your own settings are in `~/Library/Application Support/Coach`. They are private. Do not share them.
- Vita is friendly and wears sports or normal clothes. Nothing sexual.
- If the model guide in `tools/guide` is ever used in the app, it needs a credit to toyxyz (CC BY 4.0).
