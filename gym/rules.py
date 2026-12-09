MOVES = {"up": (0, -1), "right": (1, 0), "down": (0, 1), "left": (-1, 0), "wait": (0, 0)}


def evaluate(path, pass_beat):
    if len(path) != 5 or any(move not in MOVES for move in path) or pass_beat not in range(1, 6):
        raise ValueError("Record five legal steps and choose a pass beat from 1 to 5.")
    x, y = 0, 4
    positions = [[x, y]]
    for beat, move in enumerate(path, start=1):
        dx, dy = MOVES[move]
        x, y = x + dx, y + dy
        if not (0 <= x <= 4 and 0 <= y <= 4):
            raise ValueError(f"Beat {beat}: Moving {move} takes your ghost off the court.")
        positions.append([x, y])
    if pass_beat % 2 == 0:
        score, explanation = 0, "Intercepted. The defender covers the passing lane on even beats."
    elif positions[pass_beat] != [2, 2]:
        score, explanation = 0, "Missed connection. Your ghost was outside the catch zone when the pass arrived."
    else:
        score, explanation = 2, "Ghost assist! Your teammate caught the pass in the open lane and finished for two."
    return {"score": score, "explanation": explanation, "positions": positions, "pass_beat": pass_beat}
