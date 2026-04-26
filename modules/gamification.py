from modules.database import add_badge


def get_level(xp):
    if xp < 100:
        return "Beginner"
    elif xp < 250:
        return "Explorer"
    elif xp < 500:
        return "Scholar"
    elif xp < 800:
        return "Master"
    else:
        return "Legend"


def calculate_xp(score, total, mode="quiz"):
    xp = score * 10

    if score == total:
        xp += 20

    if mode == "boss":
        xp += 50

    return xp


def assign_badges(user_id, score, total, mode, level):
    badges = []

    if score > 0:
        add_badge(user_id, "First Quiz Completed")
        badges.append("First Quiz Completed")

    if score == total:
        add_badge(user_id, "Perfect Score")
        badges.append("Perfect Score")

    if mode == "boss" and score >= total * 0.7:
        add_badge(user_id, "Boss Battle Winner")
        badges.append("Boss Battle Winner")

    level_badge = f"{level} Badge"
    add_badge(user_id, level_badge)
    badges.append(level_badge)

    return badges