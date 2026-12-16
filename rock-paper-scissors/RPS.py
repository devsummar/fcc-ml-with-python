# Rock Paper Scissors player.
# The four opponents (quincy, kris, mrugesh, abbey) are all deterministic, so this
# player keeps its own copy of each opponent's logic, checks after every round
# which copy predicted the opponent's actual move, and plays the counter to the
# prediction of the copy that has been right most often recently.

BEATS = {"R": "P", "P": "S", "S": "R"}  # BEATS[x] is the move that beats x

state = {
    "my_last": "",
    "preds": None,
    "scores": {},
    "models": None,
}


def make_models():
    """Fresh copies of the four opponent strategies, with their own state."""

    def quincy(prev_opponent_play, counter=[0]):
        counter[0] += 1
        choices = ["R", "R", "P", "P", "S"]
        return choices[counter[0] % len(choices)]

    def kris(prev_opponent_play):
        if prev_opponent_play == "":
            prev_opponent_play = "R"
        return BEATS[prev_opponent_play]

    def mrugesh(prev_opponent_play, opponent_history=[]):
        opponent_history.append(prev_opponent_play)
        last_ten = opponent_history[-10:]
        most_frequent = max(set(last_ten), key=last_ten.count)
        if most_frequent == "":
            most_frequent = "S"
        return BEATS[most_frequent]

    def abbey(prev_opponent_play, opponent_history=[],
              play_order=[{"RR": 0, "RP": 0, "RS": 0, "PR": 0, "PP": 0,
                           "PS": 0, "SR": 0, "SP": 0, "SS": 0}]):
        if not prev_opponent_play:
            prev_opponent_play = "R"
        opponent_history.append(prev_opponent_play)
        last_two = "".join(opponent_history[-2:])
        if len(last_two) == 2:
            play_order[0][last_two] += 1
        potential_plays = [prev_opponent_play + m for m in "RPS"]
        sub_order = {k: play_order[0][k] for k in potential_plays}
        prediction = max(sub_order, key=sub_order.get)[-1:]
        return BEATS[prediction]

    return {"quincy": quincy, "kris": kris, "mrugesh": mrugesh, "abbey": abbey}


def player(prev_play, opponent_history=[]):
    # A new match starts with an empty prev_play, so reset everything then.
    if prev_play == "" or state["models"] is None:
        state["models"] = make_models()
        state["scores"] = {name: 0.0 for name in state["models"]}
        state["preds"] = None
        state["my_last"] = ""
        opponent_history.clear()
    else:
        # Score each model on how well it predicted the opponent's last move.
        for name, predicted in state["preds"].items():
            state["scores"][name] *= 0.9  # favour recent accuracy
            if predicted == prev_play:
                state["scores"][name] += 1.0

    opponent_history.append(prev_play)

    # Ask every model what the opponent is likely to play next. Each opponent
    # decides from our previous move.
    preds = {name: model(state["my_last"]) for name, model in state["models"].items()}
    state["preds"] = preds

    best = max(state["scores"], key=state["scores"].get)
    guess = BEATS[preds[best]]

    state["my_last"] = guess
    return guess
