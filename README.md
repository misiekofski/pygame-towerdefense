# Sci-Fi Tower Defense

A minimal single-file tower defense game in pygame. Defend the red exit from
incoming alien ships by placing turrets along the path.

## Run

```
pip install -r requirements.txt
python main.py
```

Tested with Python 3.10+ and pygame 2.5+.

## Controls

| Input            | Action                              |
|------------------|-------------------------------------|
| Left click       | Place a turret on an empty cell     |
| Hover a turret   | Show its range                      |
| `Space` / button | Start the next wave                 |
| `R`              | Restart after game over / victory   |
| `Esc`            | Quit                                |

## Rules

- You start with **20 lives** and **150 credits**.
- Each turret costs **50 credits**. Killing an enemy gives **+5 credits**.
  Surviving a wave gives **+25 credits**.
- Each enemy that reaches the red exit costs you **1 life**.
- There are 5 waves. Survive them all to win.

## Project layout

```
PygameTowerDefense/
  main.py            # everything: game loop, towers, enemies, HUD
  requirements.txt
  README.md
```

## Ideas for the next iteration

- More tower types (slow / splash / sniper) with different costs.
- Tower upgrades on right-click.
- Multiple maps loaded from JSON.
- Sound effects and a title screen.
