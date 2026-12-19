# Dinosaur Cannon Game

A classic cannon game, cyborg-dinosaur themed, built with **Kivy** (Python).
University project by Samuele Pittore; full design description in `Game Report.pdf`.

![Main menu](docs/screenshot-menu.png)
![Main game](docs/screenshot-game.png)

## Run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python Main.py
```

The game opens in a 1280×720 window. For the original fullscreen mode:

```bash
DINO_FULLSCREEN=1 python Main.py
```

First launch asks for a username and an avatar; progress is stored locally
in `leaderboard.txt` / `login_session.txt` (created at runtime, not tracked).

## How to play

**Main Game** — defeat the Dinocyborgs across levels, up to the final boss
Cyrannus. The pterodactyl carries a mirror that reflects your laser.

| Key | Action |
|---|---|
| `A` / `D` | Move left / right |
| `W` / `S` | Rotate cannon |
| `Space` | Fire bullet |
| `L` | Fire laser |
| `M` | Fire meteor caller |
| `P` / `O` | Increase / decrease power |

**Extinction Modality** — meteors fall from the sky; survive as long as you
can. `A`/`D` move, `W`/`S` rotate, `Space` fires the laser. Your score goes
to the leaderboard (top 3 podium in Options → Leaderboard).

## Assets

The original sprite/music folders were never committed, so `img/` and
`music/` now contain procedurally generated placeholder art and synthesized
audio. Regenerate them with:

```bash
pip install -r requirements-dev.txt
python tools/generate_assets.py   # audio encoding needs ffmpeg
```

Drop real art/audio with the same filenames into `img/` / `music/` to
replace the placeholders — no code changes needed. Missing audio files are
handled gracefully (silent) instead of crashing.

## Tests

```bash
pip install pytest
xvfb-run -a python -m pytest tests/ -q   # or plain pytest with a display
```
