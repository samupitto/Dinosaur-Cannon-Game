"""Smoke tests: assets referenced by Main.py exist, leaderboard parsing is
robust, and projectile math behaves. Run with a display or xvfb:

    xvfb-run -a python -m pytest tests/ -q
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)


def test_referenced_assets_exist():
    src = open(os.path.join(ROOT, "Main.py")).read()
    images = set(re.findall(r'asset\("img", "([^"]+)"\)', src))
    images |= set(re.findall(r'"img/([^"]+)"', src))
    sounds = set(re.findall(r"load_sound\('([^']+)'\)", src))
    assert images and sounds
    for name in images:
        assert os.path.getsize(os.path.join(ROOT, "img", name)) > 0, name
    for name in sounds:
        assert os.path.getsize(os.path.join(ROOT, "music", name)) > 0, name


def test_leaderboard_roundtrip(tmp_path):
    import Main
    path = str(tmp_path / "leaderboard.txt")
    Main.update_leaderboard(path, "alice", 10, "img/tyrannobro_icon.png")
    Main.update_leaderboard(path, "bob", 25, "img/stegosabro_icon.png")
    Main.update_leaderboard(path, "alice", 5, "img/tyrannobro_icon.png")  # lower: ignored
    board = Main.read_leaderboard(path)
    assert board["alice"]["points"] == 10
    assert board["bob"]["points"] == 25
    # malformed lines are skipped, not fatal
    with open(path, "a") as f:
        f.write("garbage line\nmallory,notanumber,img/x.png\n")
    assert set(Main.read_leaderboard(path)) == {"alice", "bob"}


def test_projectile_math():
    import Main
    vx, vy = Main.velocity_decomposition(10, 0)  # cannon straight up
    assert abs(vx) < 1e-9 and abs(vy - 10) < 1e-9
    assert Main.collides(((0, 0), (10, 10)), ((5, 5), (10, 10)))
    assert not Main.collides(((0, 0), (10, 10)), ((50, 50), (10, 10)))


def test_missing_sound_is_silent_not_crash():
    import Main
    sound = Main.load_sound("does-not-exist.mp3")
    sound.loop = True
    sound.play()
    sound.stop()
