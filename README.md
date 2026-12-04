# Hostel Heights

An original pixel-art-inspired Pygame adventure set in a three-floor hostel. Each floor has two rooms and a shared hall; Dev lives in Hall 1 with Aarav, Isha, Kabir, and Zoya. Visit the ground-floor mess for breakfast, lunch, and dinner, then complete missions across the library and music room.

## Run

```powershell
.\.venv\Scripts\python.exe main.py
```

Pygame is already installed in this project's `.venv` environment. If you move the project to another computer, recreate it with:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Controls

- `A` / `D` or arrow keys — move
- `Space` — jump
- `W/S` or up/down arrows — climb; move sideways near a landing to exit
- `E` — talk, pick up, or use doors
- `F` — friendly spar action during the Hall 1 practice mission
- `Esc` — quit
- `P` — pause / resume
- `R` — restart after completing the story

## Updated renderer and regression checks

Keep `presentation.py` beside `main.py`. The new renderer uses clear text at window resolution, wrapped dialogue, three distinct floor palettes, furnished rooms, transparent lighting, and aspect-preserving resizing. Gold markers show the current objective. The timer pauses while dialogue is visible. Physics runs at a fixed 60 updates per second.

Progress lasts for the current session only. Test ladder travel, jumping, mission completion, reward protection and rendering with:

```powershell
.\.venv\Scripts\python.exe -m unittest test_game -v
```

The game is drawn at a low internal resolution and cleanly scaled up for a crisp, original pixel-art look. It does not use or reproduce Terraria assets. Complete missions quickly to build your score multiplier; running out of mission time or falling from the route only costs points and restarts the current timer. The sparring mission is non-graphic practice: after three friendly hits, Dev and Aarav end the match, make up, and continue the story together.

