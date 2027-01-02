# Wild Ridge
Realistic first-person hunting game in the browser. Eleven guns, six hunts, an endless one and a long Big Monster Hunt, a friend, a dog and a horse, animals with their own behaviour. Works on phone and computer.

## Play
`python3 server.py 8466` in this folder, then open http://localhost:8466

| | Computer | Phone |
|---|---|---|
| Walk, run | WASD, Shift | left stick, push right up to run |
| Look | just move the mouse, no holding (near an edge it keeps turning), or arrow keys | drag anywhere on the right |
| Shoot | left button or Space | bullet button (drag on it to keep aiming) |
| Aim, scope | right button, or E | target button |
| Change gun | 1 2 3, Q or wheel | tap a gun |
| Reload, crouch | R, C | round arrow, down arrows |
| Dodge (boss fights) | Z | Dodge button (red = now) |
| Lure, scent spray | G, T | apple button, spray button |
| Horse, camera | H, V | horse button, camera button |
| Flashlight (Big Monster Hunt) | L | flashlight button |
| Flare gun (Big Monster Hunt) | last number key, or F | flare gun next to the guns |
| GPS bullet (Big Monster Hunt) | G | GPS button |
| Backpack with map | M, Tab or I | backpack button (lure, meat, spray, horse, camera and Ask Sam are inside) |
| Pause | P or Esc | menu button |

## Easy, Medium, Hard
Chosen before each hunt and in a room (each player picks their own; the leader's choice sets how well animals notice you). Numbers are in `MODES`.
- **Easy:** all animals are on the map, compass and screen. Attacks take 0.6x, animals notice you less.
- **Medium:** friends and dogs mark animals.
- **Hard:** you are alone. No friends, no dogs, no footprints, and no animals on the map, compass or screen. You find them with your eyes and ears. Attacks take 1.5x, double coins from animals.

## Guns
- You start with only the **handgun**: 12 rounds, one shot per press, quick reload, you walk faster, double points. Short range.
- **From the gun shop** (coins and level, in this order): revolver, shotgun, Cowboy rifle, Scout sniper, sniper, crossbow (almost silent), twin shotgun, Quick sniper, Thunder sniper, and last the assault rifle (level 8). You carry up to three guns. Each gun has four upgrades and its own designs. Only game coins, never real money. Prices: `GUNS`, `DESIGNS`.

## Collect, track, lure
- Walk to an animal you hit (gold bag, gold square on the top bar) and **skin it** (E, `startSkin`): the hide rolls off in 3.4 seconds, no blood. You get meat, XP and coins. Geese and hares are picked up at once, and the dog can fetch them. Sell meat in the shop. The red line on the top bar is where you look.
- Skinning also gives meat to put down (B, `useMeat`). Wolves, panthers, bears and foxes come to it (`meatCalls`).
- Only one animal at a time has footprints (`quarry`, `layTrails`): the nearest one on your list. When it is down, the next one gets a trail. They stay 15 minutes. None on Hard. They are big, dark and drawn through the grass. Walk near fresh ones and they glow orange; the orange arrow on the top bar shows the way (`layTrail`, `track`).
- Wind: animals smell you better when the wind blows from you to them (`smell`). Scent spray hides you for 60 seconds. A lure (apples) brings plant eaters near for 90 seconds.
- The top bar shows N, E, S, W, Sam, your dogs (paw), the cabin, and only the animals you know about: you see them, follow them, or Sam told you (`known`).
- **Sam** talks (`VOX`, `vox`; all lines are in `assets/voices.mp3`, made with vidIQ voices Chris and River). Y asks him what he sees; he says the animal, the meters and the direction (`whereIs`) and marks it on the screen and the map (`markIt`). He walks with you, stops wolves and other hunters, and helps after your first shot. His animals give half points. Advanced > Friend Sam turns him off. His moves come from Grumblewood (`assets/moves.json`).

## Friends, dogs, backpack, intro
- **Friends and dogs** (`CREW`, `Mate`, `Hound`): Sam finds animals, Jake finds things, Tom skins, Ben gives health, Leo guards; Rex scares attackers, Dash holds an animal, Pip digs up coins. Hire and level up (3 levels) with game coins in the shop or the cabin. Three friends and one extra dog at a time. They stay home in rooms. Voices: `assets/voices2.mp3` (vidIQ).
- **Backpack** (`SACK`, `openSack`, `paintMap`): map plus all items; on phones the item buttons live only here.
- **How to play** (`GUIDE`, `openIntro`, `first`): a picture tutorial for each of the 7 games. It opens by itself the first time you enter that game, and again with How to play (`openHow`). Only the first one (hunting) has Sam's voice. Pictures `intro1-6.jpg`, `how-*.jpg` and `c-*.jpg` are screenshots from the game.

## Dog, horse, camera, cabin, rain
- **Dog** (`Dog`): follows footprints, points at animals on your list, warns, and learns tricks by level (`TRICKS`, `DOG_XP`). Colour and name are chosen in the cabin. Only you see your own dog.
- **Horse** (`Horse`, `useHorse`): call, get on, get off. Other players see you ride (flag 32).
- **Camera** (`useCam`, `snap`): 1 to 3 stars for size and place in the picture. Aim: it zooms and follows the animal by itself, and the frame turns green at 3 stars. The best photo of each animal is kept in this browser only (`ph_...`). **Photo walk** (`calm`) has no guns, no clock, and nothing attacks.
- **Cabin**: stands in every hunt near the start (`placeCabin`). The door and window are open: walk in and out, no loading, also in a room. The room (`homeS`) is its own scene drawn at the same place (`homeOn`, `cabWalk`, `cabRay`, `footAt`). You are safe inside, but shots at a boss from there are weak. E opens the menu for furniture, dog and friends. Inside (`makeHome`): animal heads on the wall (`HEAD_AT`, `makeHead`, `paintHeads`), each with "Highest recorded" weight and height, the rarest colour you got, and medals. Two boards show the biggest and the rarest fish. Furniture prices are in `FURN`. The size is in `CW`, `CD`, `WH`; things you bump into are in `WALLS` and `HOME.rect`.
- **Fish tank** (`makeTank`, `paintTank`, `tankStep`): up to 14 of the fish you caught (lake, ice and sea) swim in it, rarest first. E there feeds them.
- **Hunting book** (`cabBook`, `openBook`): on a stand in the cabin, and in the menu. Tabs: Not caught yet (dark shapes and where they live), Caught, All. It has all animals, bosses, colours and all 333 fish.
- **Rain** (`startSur('rain')`): animals hear and see less, footprints wash away. A snow storm in snow places.
- Monkeys, snakes and eagles are only for photos. New bodies are shaped in code from the models we had (`moreBodies`, `reshape`).

## Rare colours, measuring, fishing, camp, weekly challenge
- **Rare colours** (`RARE`, `RARITY`, `rollRare`, `coatOf`): about 18 in 100 animals. Uncommon: Shadow, Patchy, Copper. Rare: Albino, Silver. Epic: Ice blue, Ruby. Legendary: Golden. Mythic: Rainbow, Galaxy. Rarer pays more (1.5 to 10 times). Geese have no rare colours.
- **Measure** (`startMeasure`, `CM`, `KG`): E at an animal you hit measures it first, then E skins it. Records go in the book and the cabin.
- **Fishing** (`FISH`, `startFish`, `fishGun`): E at the lake, or on the ice. Wait for the bite, then hold to pull and let go when the line turns red. A loose line for 5 seconds loses the fish (`gone`). 33 kinds; each place has its own.
- **Camp** (`startCamp`, `campDo`): in the backpack, solo hunts only. Cook meat for health or faster running, hear Sam's stories, sleep to go back.
- **Weekly challenge** (`WEEKS`, `WEEK`): 8 hunts with special rules, a new one each week from the player's clock. The first win each week gives 300 coins and a gun design.

## Sea fishing, fishing shop, monster fishing, daily gift
Own block in `index.html` (`SEA FISHING`), own scene (`seaS`), state `'sea'`, saved in `prof.sea`. Menu buttons: Fishing, Daily gift.
- **Waters** (`WATERS`, `SEA_FISH`): 20 waters with 15 fish each, 300 kinds, Common to Mythic. Catch 5 kinds to open the next water (`waterLock`); far waters also need a better boat. Drive to a fish spot for better luck. Thumbnails are `assets/sea1-20.jpg`.
- **Scenery**: `makeLand` (islands `landY`, forests, plants, waterfalls, far mountains `farRing`, `peaks`), `makeFloor` and `plantFloor` (sea floor, coral, water plants; `CLEAR` = depth and murk of each water), see-through water, `seaMirror` (real mirror picture on the water), `cumulus` (clouds).
- **Towns** (`TOWNS`, `townSpot`, `TownKit`, `makeTown`): every water has a city (7) or a village (13) with a pier, a fish shop, an arena, people (`FOLK`) and houses you can enter. A whole town is one mesh with one shader (`townMat`: walls, rooms behind windows, roofs, lamps). Cities have a lift to the roof of the tallest house.
- **On foot** (`goAshore`, `walkStep`, `groundAt`, `blocked`): F or the green button near a pier or a flat shore. You can also fish from the pier or the shore.
- **Keeping fish** (`seaP.hold`, `KEEP`, `keepFish`, `openKeep`): a caught fish goes into the ice bucket (stays fresh), the ship tank (alive, worth more), the bag (stinky after 5 minutes, worth little) or back to the water. Coins only come when you sell in the fish shop.
- **On land** (`walkStep`, `talkTo`, `startFun`, `townFinds`): the stick of the hunt also walks here. People (`PEOPLE`, `SAYS`) are from the computer and ask for a fish (`seaP.ask`). Three games: cans, town run, crab catch (`funStep`, `MEDAL`). 7 stars and 3 chests in each town (`seaP.got`, one bit each).
- **Fish battle** (`turnOf`, `fighter`, `startBat`, `batStep`): in the arena of each town, or Fishing > Fish battle. Turn by turn with up to 3 fish from the ship tank: Dash, type hit, Guard, and a power move with its own name for each of the 300 fish. Five types (`ELS`), bubbles as energy, a ring to tap for more damage. A fish that loses swims away for good. Rivals: `RIVALS`. A friend battle (`batRoom`) uses the room server with its own letters; both phones work out the same turn, so nothing in `turnOf` may be random.
- **Fishing together** (`seaRoom`, `seaPump`, `palStep`): Fishing > Play together. The leader picks the water, friends come along; everybody drives, walks and fishes there. Each phone has its own fish. `SEA_MAX` is 4 (what Dad approved); `server.py` itself lets 6 in, so 5 players need no server change, only Dad's yes.
- **Fish you can see** (`shoals`): one kind swims at each fish spot, so throw from a distance. A boat too close scares them (`flee`) and the spot moves. A throw into the shoal often gives that kind.
- **Catch** (`rodShow`, `flexy`, `holdHand`): the fish jumps into your two hands, light shines behind it, and it struggles (the body bends in the shader).
- **Battle camera** (`batStep`, `B.cam`): flies around the fight; full circles for the power move and the power-up. Power-ups (`BUFF`) cost 2 bubbles and last 3 turns; each fish type has its own.
- **Cast** (`CAST` = the curve of the arms, `castPose`, `castFly`, `hangStep`): the float hangs from the rod tip and swings (`hangStep`), the weight bends the rod, and after `REL` seconds it flies with real gravity. Loose line lies on the water, `windIn` takes it in, `ring` draws circles.
- **Rod** (`makeRod`, `rodPose`): cork grips, reel with a turning spool, rings with the line through them (`rodG.eyes`, `thread`). The rod is a spring, the line is a rope of 24 points (`ropeStep`), the left hand turns the reel, and the fish fights at the end of the line (`hookFish`).
- **Fishing** (`fight`, shared with the lake and the ice): tap when the bar is full, pull when the float goes under, hold to pull, let go when it is red, lean against the fish. Computer: WASD drives, click fishes, Q changes bait. Phone: hold the up arrow to go, swipe the screen to turn, lean and steer, and use the round button (you can also slide the thumb that holds it).
- **Shop** (`RODS`, `GEAR`, `BAITS`, `BOATS`): shop tab Fishing, game coins only. The gear also works at the lake in a hunt.
- **Monsters** (`MONS`, `monStep`): 6 monsters, no guns. Steer away, let go in a big wave, tap when it jumps. Later ones attack faster (`hard`). If you lose, the boat is fixed and nothing is lost.
- **Daily gift** (`GIFTS`, `WHEEL`): one free gift and one free spin a day. Every prize is good, a missed day loses nothing, and it can never be bought.

## Bosses, berries, crafting, bear traps
- Every hunt except the weekly one ends with a boss (`BOSS`, `KIND` with `boss: true`): Golden Valley Iron Tusk (giant boar, Rare, fire trail), Misty Woods Bigfoot (Mythic, falling rocks), First Snow Black Alpha (Epic, jumps through shadows), Deep Jungle Great Tiger (Epic, lightning), Red Canyon Werewolf (Legendary, night falls, its howl heals it until you hit it 4 times), Frozen Lake Ice King (Legendary, ice spikes).
- They have 3600 to 7000 health (times 0.7 on Easy, 1.3 on Hard, more with friends), one shot takes 9% at most, and they never run away (`Animal.boss`, `Animal.power`). A coloured circle shows where magic will hit (`zone`, `updateZones`); each player checks only their own hits. The bar over the head is `updateBossBar`.
- E takes the trophy (`trophy`): book page, cabin head, measuring card. In a room everybody gets it.
- Berries and scrap lie near you (`FINDS`, `updateFinds`). Backpack > Craft (`RECIPES`): medic kit (K, 50 health), bear trap (X), four lures that call different animals (`LURES`; golden berries call a rare colour).
- E puts meat on a bear trap. Meat on a trap calls the boss early. A trap holds a boss 6 seconds (shots do 50% more), other animals 14 seconds (`updateTraps`).

- Dodge (`dodge`, `updateDodge`): works every time when an attacker is closer than `DODGE` meters, until that attack is over. Too early does not help. 1.3 seconds between dodges.
- The Werewolf (`were`) and Great Tiger (`storm`) bodies are made in `moreBodies`: fangs, claws, mane and eyes are added there.

## Big Monster Hunt
Menu card "Big Monster Hunt". A long, scary night hunt, alone, planned for 20 minutes or more. Own block in `index.html` (`BIG MONSTER HUNT`), state in `bigH`, own page load with `?big=1` (`BIG`): the map is 2 times wider (`BM`), 4 times the area. The other hunts keep the old map. The small monster hunt after a hunt (`startMonster`) is still there.
- **It hunts you from the start** (`huntStep`): after 28 seconds it comes, as fast as you run. It bites you 3 times and runs away (`bit`), or it runs at once when you hit it more than 5 times (`hurt`). It runs away at 2.4 times its top speed and turns to one side in the dark (`veer`), so you lose it (`hideStep`). Then it creeps up behind you (`sneak`, listen for twigs). A flare keeps it away the longest (`leaveYou`). Before you have all 5 signs its health stays over 50%. Its health bar is always under the compass. It is very strong in every mode (`BIG_HP`).
- **Bites** (`BIG_BITE`): 30 health on Medium, 45 on Hard, up to 3 times (`BIG_BITES`), then it runs. It jumps to where you will be, so only a dodge (Z), a flare or many hits save you. Health never comes back by itself, only with a medic kit. After 45 seconds without a bite it leaves (`long`).
- **Together** (`startBig`, `bigSync`, `bigAll`): Play together in the start panel, up to 4 players. The leader's game runs the monster and sends its dice (`lay`), so everybody has the same places. Signs, flares and GPS count for all; boxes, bullets and pages are for each player. A friend can also type the letters in the normal menu (`otherPage` loads the right page).
- **Levels:** `BIG_GUNS`. Easy: assault rifle and sniper with 1.7 times damage, health never ends (`endless`). Medium: handgun and sniper. Hard: only the sniper. The flare gun is always the last gun (`slots`).
- **Way:** 5 signs (`CLUE`, the `?` on the compass) > the monster walks around its home (`!`) > big fight > it runs away (`bigFlee`) > fight > it runs away again > last fight > sunrise. The monster is a surprise, one of 6 (`DAY_BOSS`), never the same two times in a row. After one minute near a sign the `?` moves to the exact place.
- **Own backpack** (`own()`, `bigH.own`): loaded guns, 2 flares, 3 GPS bullets, 6 cameras, 8 medic kits. Nothing from the normal hunts is used up. Meat comes only from animals you hunt.
- **GPS bullets** (`loadGps`): G or the GPS button puts one in the gun. If it hits, the compass and the map show the monster for 30 seconds.
- **Camps, houses and towers** (`putSpots`): 12 camps, 8 empty houses you can walk into and 3 watch towers, each with a box. 7 camps and the towers: bullets for all guns, medic kits, flares, 6 bear traps. 5 camps and the houses (`q.one`): bullets for one gun, by chance. 16 story pages by Ada and Otto (`PAGES`). Boxes fill up again after 4 minutes. With no bullets at all there is a box in the cabin.
- **Watch towers** (`useTower`, `towerWalk`): climb with E. From the top you see camps and the monster on the map. It cannot bite you there, but it shakes the tower; the fourth time you fall.
- **Flare gun** (`holdFlare`, `flareGun`, `flareStep`): the last number key holds it like a gun, F shoots at once. Lights the land with the `flareL` uniform in `haze()`.
- **Monster traps** (`addSnare`, `snareStep`): rope and sticks under leaves. Go around or break them. Press E 7 times to get free. It makes a new one each time it runs away.
- **If you lose** you wake up in the cabin (`wakeUp`), two times. The third time the hunt is over.
- **Flashlight:** the `torch` uniform in `haze()`. With the light off the monster sees you from 15 m, not 28 m.
- **Jump scares** (`scareCross`, `scareBehind`, `scareCam`): about every 85 to 150 seconds, a copy that cannot hurt you. No fast flashing, no blood. The button before the hunt turns them off (`jumpy`).
- `SIZE / CELL + 1` must be a whole number and `CELL` must have one decimal, or the world turns black.

## Reasons to come back
All in `index.html`, saved in the player's browser (`prof`). No server, no real money.
- **Daily missions:** three a day plus two team missions (`MISSIONS`, `TEAM`, `missions`). All three open a chest (`CHEST`). A chest that was not opened is given the next day.
- **Animal book:** count, biggest, longest shot and medals for each animal (`toBook`, `medalAt`).
- **Legendary animals:** colour, size and prize are in `LEG`. The chance goes up after each hunt without one (`maybeLegend`). Blue footprints. Each gives a gun design that coins cannot buy.
- **Surprises:** fog, a dark night with a wolf pack, or a race against another hunter (`startSur`). Rooms get fog and night, no race.
- **End of a hunt:** what is almost reached (`paintAlmost`) and, in rooms, awards (`paintAwards`).

## Play together
Menu > Play together. One player makes a room and gets 4 letters; up to 3 friends type them. Players are Red, Blue, Green and Yellow (no names, no chat). Points, goals, meat, XP and coins are shared. No health left means a 12 second rest, then you come back next to a friend. Sam stays home.
- The leader's game runs the animals and sends them about 8 times a second; the others send their place, hits and bites (`PLAY TOGETHER` in `index.html`). If the leader leaves, the hunt ends.
- `server.py` only passes messages on. Online it runs in its own small container `wildridge-api` (`server-compose.yml`); Dad approved it 2026-12-26.
- Raise `NET_V` when the messages change, so old and new versions do not mix.

## Hunts
1. **Golden Valley:** 4 deer with antlers, 5 boars, 3 foxes, 5 geese, Iron Tusk.
2. **Misty Woods:** 2 deer, 4 boars, 2 bears, 9 wolves in packs, Bigfoot.
3. **First Snow:** 3 deer, 4 geese, 1 bear, 8 wolves, and the Black Alpha.

- **Deep Jungle** (always open): 4 spotted deer, 3 buffalo, 2 crocodiles, 4 black panthers, and the Great Tiger. Parrots fly over; they are not a target.
- **Red Canyon** (always open): 5 mountain goats, 4 hares, 5 wolves, the Werewolf.
- **Frozen Lake** (always open): 2 polar bears, 2 moose, 3 deer, 2 foxes, the Ice King.
4. **Endless Wild:** open from the start, no clock, never ends. Every day has new weather (sunrise, fog, sunset, snow, full moon, jungle, desert, ice) and a bigger list. Wolves and boars get 2% faster a day (stops at 25%), a boss (`DAY_BOSS`, all six in turn) comes every 5th day, and a finished day gives one heart back. Stars for reaching day 3, 6 and 10. Change it with `DAY_KINDS`, `DAY_COUNT` and `DAY_FASTER`.

No hunt has a time limit. Health is 0 to 100 (`BITES`, `BOSS_BITE`, `heal`); it comes back slowly after 8 safe seconds.

**Monster Hunt** (`planMonster`, `startMonster`, `hideStep`): after every solo hunt the end screen asks "Would you like to continue?". A boss hides in a dark map. You get 6 cameras: J puts one down, N shows the pictures (both also in the backpack), E takes one back. It runs away at 66% and 33% health.

In every hunt except Endless Wild, a finished goal gives 20 health back.

Finish a hunt to open the next. Mother deer (no antlers) cost 100 points. Head and heart shots, distance and health left give more. Animals hear running and shots; crouch to sneak. Deer run, foxes zigzag, boars charge, wolves circle and lunge, bears stand up before they charge (sometimes it is a bluff), a buffalo herd charges together, crocodiles float in the lake and rush out when you are close to the edge, panthers sneak low, geese fly in a V. Kid friendly: no blood, animals just lie down.

## Change things
Look for `TWEAK ME` near the top of the script in `index.html`: walking speed, health, aim help, how well animals hear, amount of grass, every gun and every hunt. Looks of the places: `LOOKS`. Animals: `KIND`.

## How it is made
- One `index.html` with three.js (from jsDelivr, needs internet). No build step.
- `assets/`: photo textures, plant cut-outs and animals. Made with AI picture and 3D tools on free promo credit; `sand.jpg` and `planks.jpg` are free CC0 photos from Poly Haven; guns, hands, the horse (`tools/bake-horse.html`) and the cabin are built by code; all sounds except the voices are made by code.
- **Smooth:** `pace()` lowers the sharpness (`dpr`, never below .9) when pictures come too late (`late`) and remembers it (`wr_dpr`). Everything new must be prepared before it is seen: `heat` (animals), `setOff` (trophies), `readyArena` (fish battle). The inside of the cabin is drawn only when you are in front of it.
- `tools/monsters.py` (with `monsters-bake.py`) makes Bigfoot and the Werewolf in Blender: the body is built from round shapes, then baked to a light model with its own colour and bump picture (`foot.*`, `were.*`). They stand up (`M.man`), so legs, arms, fall, hit places and hair have their own small rule in `Animal`. Run: `Blender -b --factory-startup -P tools/monsters.py -- foot`. Then draw the icons again with `T.portraits()`.
- `tools/people.py` makes the town people in Blender the same way (`man`, `lady`, `kid`: `.bin`, `.json`, colour, bump and mask picture). The mask says where top, trousers and hair are, so `PEEPS` can give each person their own clothes, hair, skin and size (`peepMat`). They load when you go fishing (`loadPeople`). Friends in a fishing room use them too. Run: `Blender -b --factory-startup -P tools/people.py -- lady`.
- `tools/scenery.py` makes the scenery of the fishing waters in Blender: pines, a leafy tree, a palm, rocks, a stone gate, water lilies, reeds, a log and a log cabin (`scenery.bin`, `.json`), the twigs (`leaves.png`) and a picture of each tree (`far-*.png`). In the game `loadKit` reads them, `dressLand` places them, and `sceneStep` turns the nearest trees (`NEAR`) into 3D and draws only what is in front of you. The far trees are the pictures, so the change is hard to see
- The same file makes the hunting friends `sam`, `jake`, `tom`, `ben` and `leo` (`FRIEND`: face, body and colours). They have their own clothes and hat in the picture. Their mask is small and only says what gets the colour of a player in a room (`teamCol`, `TEAM_BODY`). Sam loads at the start, the others when you have them (`loadBody`).
- `tools/bake-animals.py` turns `tools/animal-src/*.glb` into animals with a moving skeleton. `tools/cut-out.py` removes the pink background from plant photos. `tools/tile.sh` makes a photo repeat without edges.
- Speed: light and shadow are painted once per hunt; sharpness goes up and down by itself to stay near 60 fps. Advanced > Graphics can fix it.
- Fur: close animals get real hair, drawn as thin layers (`furMat`, `shareHair`). The layers are a shared budget, so a whole wolf pack stays fast. Hair length per body part is set in `readModel`.
- Coats: fox, bear, spotted deer, buffalo, crocodile, panther and tiger and the newer animals are painted by the shader (`PAINT`). Each coat has its own small program so loading stays short.
- The jungle uses the same hills with its own trees and plants (`WORLD`, `setWorld`, `LOOKS.jungle`). The canyon and the frozen lake have their own hills (`LAND`).
- Animal pictures in the hunt list: run `tools/save-icons.py`, open the game on localhost, wait for the menu, then run `T.portraits()` in the console.
- No freezes: `warmUp` draws the chosen hunt's animals once behind the loading screen, `heatRest` makes the others ready in the menu, and animals are reused (`POOL`), never thrown away.
- Address switches: `?fps` shows speed, `?q=high` or `?q=med` sets graphics. On localhost, `window.T` has test helpers.
- Saves: only in the browser (`wr_...` in localStorage).

## Put it online
`./deploy.sh` (also runs after every commit). Undo: `./deploy.sh rollback`.
