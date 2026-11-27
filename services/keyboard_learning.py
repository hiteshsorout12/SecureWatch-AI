import json
from pathlib import Path


PROFILE = Path(
    "behavior/owner_keyboard.json"
)


def load_profile():

    if not PROFILE.exists():

        return {

            "interval": 0,

            "keys": 0,

            "samples": 0

        }

    with open(PROFILE, "r") as file:

        return json.load(file)


def save_profile(profile):

    PROFILE.parent.mkdir(

        exist_ok=True

    )

    with open(PROFILE, "w") as file:

        json.dump(

            profile,

            file,

            indent=4

        )


def update_profile(stats):

    profile = load_profile()

    n = profile["samples"]

    profile["interval"] = (

        profile["interval"] * n +

        stats["interval"]

    ) / (n + 1)

    profile["keys"] = (

        profile["keys"] * n +

        stats["keys"]

    ) / (n + 1)

    profile["samples"] += 1

    save_profile(profile)


def similarity(stats):

    profile = load_profile()

    if profile["samples"] == 0:

        return 100

    scores = []

    for key in ["interval", "keys"]:

        owner = profile[key]

        current = stats[key]

        if owner <= 0:

            scores.append(100)

            continue

        difference = abs(current - owner)

        similarity = max(

            0,

            100 - (difference / owner) * 100

        )

        scores.append(similarity)

    return int(

        sum(scores)

        /

        len(scores)

    )