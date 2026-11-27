import json
from pathlib import Path


PROFILE = Path(
    "behavior/owner_mouse.json"
)


# ----------------------------------
# Load Owner Profile
# ----------------------------------

def load_profile():

    if not PROFILE.exists():

        return {

            "speed": 0,

            "distance": 0,

            "clicks": 0,

            "scrolls": 0,

            "samples": 0

        }

    with open(

        PROFILE,

        "r"

    ) as file:

        return json.load(file)


# ----------------------------------
# Save Owner Profile
# ----------------------------------

def save_profile(profile):

    PROFILE.parent.mkdir(

        exist_ok=True

    )

    with open(

        PROFILE,

        "w"

    ) as file:

        json.dump(

            profile,

            file,

            indent=4

        )
        
# ----------------------------------
# Update Owner Profile
# ----------------------------------

def update_profile(stats):

    profile = load_profile()

    samples = profile["samples"]

    profile["speed"] = (

        (profile["speed"] * samples)

        +

        stats["speed"]

    ) / (samples + 1)

    profile["distance"] = (

        (profile["distance"] * samples)

        +

        stats["distance"]

    ) / (samples + 1)

    profile["clicks"] = (

        (profile["clicks"] * samples)

        +

        stats["clicks"]

    ) / (samples + 1)

    profile["scrolls"] = (

        (profile["scrolls"] * samples)

        +

        stats["scrolls"]

    ) / (samples + 1)

    profile["samples"] += 1

    save_profile(profile)

    print("🧠 Mouse Profile Updated")
    
# ----------------------------------
# Mouse Similarity Score
# ----------------------------------

def similarity(stats):

    profile = load_profile()

    if profile["samples"] == 0:

        return 100

    scores = []

    metrics = [

        "speed",

        "distance",

        "clicks",

        "scrolls"

    ]

    for metric in metrics:

        owner = profile[metric]

        current = stats[metric]

        if owner <= 0:

            scores.append(100)

            continue

        difference = abs(

            current - owner

        )

        similarity = max(

            0,

            100 - (difference / owner) * 100

        )

        scores.append(

            similarity

        )

    final_score = int(

        sum(scores)

        /

        len(scores)

    )

    return final_score