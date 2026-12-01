from config import D_MIN, D_MAX

D_STOP_FOLLOW = 1.7
_is_following = False

def decide(distance_m, position):
    global _is_following
    if distance_m is None:
        _is_following = False
        return "stop", 0.0
    if distance_m < D_MIN:
        _is_following = False
        return "backward", 0.4
    if distance_m > D_MAX:
        _is_following = True
    elif distance_m <= D_STOP_FOLLOW:
        _is_following = False
    if _is_following:
        if position == "left":
            return "left", 0.5
        if position == "right":
            return "right", 0.5
        return "forward", 0.5
    return "stop", 0.0
