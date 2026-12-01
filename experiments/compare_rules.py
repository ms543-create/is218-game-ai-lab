"""Compare the movement lookup with a simple conditional reference."""
import itertools
from gym.rules import MOVES, evaluate


def reference(path, beat):
    x, y = 0, 4
    at_pass = None
    for turn, move in enumerate(path, 1):
        if move == "up":
            y -= 1
        elif move == "down":
            y += 1
        elif move == "left":
            x -= 1
        elif move == "right":
            x += 1
        if not (0 <= x <= 4 and 0 <= y <= 4):
            return None
        if turn == beat:
            at_pass = (x, y)
    return 2 if beat % 2 == 1 and at_pass == (2, 2) else 0


cases = legal = wins = 0
for path in itertools.product(MOVES, repeat=5):
    for beat in range(1, 6):
        cases += 1
        expected = reference(path, beat)
        try:
            actual = evaluate(path, beat)["score"]
        except ValueError:
            actual = None
        assert actual == expected, (path, beat, expected, actual)
        legal += actual is not None
        wins += actual == 2
print(f"{cases} route/timing pairs compared; {legal} legal; {wins} scoring; zero differences.")
