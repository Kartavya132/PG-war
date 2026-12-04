# Hostel Heights

An original pixel-art-inspired Pygame adventure set in a three-floor hostel. Each floor has two rooms and a shared hall; Dev lives in Hall 1 with Aarav, Isha, Kabir, and Zoya. Visit the ground-floor mess for breakfast, lunch, and dinner, then complete missions across the library and music room.

## Run

From the project folder, create the environment and install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Then start the game:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Controls

- `A` / `D` or arrow keys — move
- `Space` — jump
- `W/S` or up/down arrows — climb; move sideways near a landing to exit
- `E` — talk, pick up, or use doors
- `Q` — enter the back room from Hall 1, visit the third-floor residents from the top landing, or leave either area at its left exit
- On floor 3, press `Q` near the left or right room to enter Room 301 or 302; use `Q` at the left exit to return
- `V` — toggle spoken dialogue
- `F` — friendly spar action during the Hall 1 practice mission
- `Esc` — quit
- `P` — pause / resume
- `R` — restart after completing the story

## Updated renderer and regression checks

Keep `presentation.py` beside `main.py`. The renderer uses clear text at window resolution, wrapped dialogue, three distinct floor palettes, furnished rooms, transparent lighting, and aspect-preserving resizing. Recessed walls and windows, perspective floorboards, thick floor slabs, and furniture shadows give the side-view hostel a 3D look. Movement and collisions remain 2D. Gold markers show the current objective. The timer pauses while dialogue is visible. Physics runs at a fixed 60 updates per second.

Progress lasts for the current session only. Test ladder travel, jumping, mission completion, reward protection and rendering with:

```powershell
.\.venv\Scripts\python.exe -m unittest test_game -v
```

The expanded building includes a playable back room and a third-floor wing with Room 301 and Room 302. Eight residents live on the third floor: Mira, Rohan, Anika, Sam, Leena, Arjun, Diya, and Vik. They walk, read, study, tidy, chat, and turn toward Dev when he approaches. A new dinner-plan mystery sends Dev through the third floor, a room search, the mess, and Hall 1.

There are now 22 residents across the building and enterable areas. After the dinner mystery, Priya starts a floor festival challenge: collect clues from Tara, Leena, and Imran in any order, then solve the back-room lantern board with the `1`, `2`, or `3` key. An incorrect choice costs points but leaves the clues intact. The clue count is shown in the mission panel.

The festival continues with a three-stop lantern relay: find a glowing lantern in the study hall, Hall 1 back room, and Room 301 in any order. Return them to Priya, then light the beacon in the third-floor hall. Animated bunting, changing window lights, lantern glows, and finale sparkles reflect the story's progress. Your collected lanterns remain collected if the mission timer expires.

Dialogue uses offline Windows voices where available (David for male characters and Zira for female characters on this computer). Text stays visible if speech is unavailable. Install both packages from `requirements.txt` on another computer; available voice names and quality depend on its operating system.

The game is drawn at a low internal resolution and cleanly scaled up for a crisp, original pixel-art look. It does not use or reproduce Terraria assets. Complete missions quickly to build your score multiplier; running out of mission time or falling from the route only costs points and restarts the current timer. The sparring mission is non-graphic practice: after three friendly hits, Dev and Aarav end the match, make up, and continue the story together.
