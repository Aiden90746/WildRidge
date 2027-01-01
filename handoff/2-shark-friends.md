# Handoff: Shark Friends (2 January 2027)

Give this file to Claude in the new account. First say: "Read this file, then wait for my next wish."

## What it is
Two things that share the same sharks. Folder: `~/Games/SharkFriends` (git, everything is saved).
1. **Browser game**, online at https://sharkfriends.187-127-97-72.sslip.io. An aquarium with seven sharks: Great White, Hammerhead, Tiger, Whale, Blue, Blacktip, and a lazy one. A shark is also a pet: it hatches from an egg, eats twice a day, plays, sleeps, gets clean and grows. It floats up if it gets no food.
2. **Mac desktop shark**, `mac/Shark.app`. It swims over the desktop, plays with the icons and is a pet too. The shark symbol in the menu bar has Feed, Name your shark, New baby shark and more. Aiden's shark is a baby Great White named Finn (unless Aiden changed it).

## Files
- `index.html`, `game.js`: the whole browser game (three.js in `lib/`, no build step).
- `mac/main.swift`: the whole Mac app. It also makes the sharks for the browser: `--export <game folder> [ids]` writes `sharks/<id>.*`. So shape and size must be the same in `KINDS` (`game.js`) and in `main.swift`.
- `mac/Shark.app` is not in git. To make it again, build `main.swift` with `swiftc`.
- `deploy.sh`: publishes. Undo: `./deploy.sh rollback`.
- There is no README.

## Good to know
- Swimming and eating are written twice, line for line: `Shark.step` in `game.js` and in `main.swift`. Change both.
- Each place keeps its own pet: the Mac, the phone and each browser. They are not linked, and they do not move to a new computer.
- When the browser window is hidden, pictures run very slowly. Do not measure speed then.
- Aiden wants: cute but real, white tummy, natural slow up and down, real hunting.

## Rules
The same as Wild Ridge: skill `game-center-rules`, never touch ALICE, every commit publishes at once, exact file names in a commit, kid friendly, free, no key or password in a file.

## Open points
- Not seen by this chat: how it runs on a real phone today. Ask Aiden.
