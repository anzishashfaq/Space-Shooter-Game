# 🚀 Space Shooter

A fast-paced arcade space shooter built with **Pygame**, featuring a scrolling starfield, glowing bullets, particle explosions, and increasing difficulty levels.

![Space Shooter Preview](screenshots/homescreen.png)

## Features
- Parallax scrolling starfield background
- Glowing player ship with animated engine flame
- Triple-shot weapon system
- Particle-based explosion effects
- Health bar + lives system
- Progressive difficulty (enemy speed & spawn rate increase with level)

## Requirements
```bash
pip install pygame
```

## How to Run
```bash
python space_shooter.py
```

## Controls
| Key | Action |
|-----|--------|
| Arrow Keys / W A S D | Move ship (all directions) |
| SPACE | Fire weapons |
| R | Restart (after Game Over) |
| ESC | Quit |

## Rules
- Destroy enemy ships for +15 points each.
- Letting enemies pass or colliding with them damages your health.
- Lose all 3 lives and it's Game Over.
- Every 200 points, the difficulty level increases.

## Theme
**Deep Space Neon** — dark indigo/purple gradient sky, cyan glowing player ship, red/orange/purple enemy ships, golden bullets.
