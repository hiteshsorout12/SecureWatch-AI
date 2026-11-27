import random

from liveness_detection.blink_detector import detect_blink
from liveness_detection.head_pose_detector import detect_head_pose


class ChallengeEngine:

    def __init__(self):

        self.challenges = [

            "BLINK",

            "LOOK_LEFT",

            "LOOK_RIGHT"

        ]

    # ----------------------------------
    # Random Challenge
    # ----------------------------------

    def get_challenge(self):

        return random.choice(

            self.challenges

        )

    # ----------------------------------
    # Verify Challenge
    # ----------------------------------

    def verify(

        self,

        frame,

        challenge

    ):

        # ------------------------
        # Blink
        # ------------------------

        if challenge == "BLINK":

            result = detect_blink(

                frame

            )

            return {

                "live": result["blink"],

                "challenge": challenge,

                "result": result

            }

        # ------------------------
        # Look Left
        # ------------------------

        if challenge == "LOOK_LEFT":

            result = detect_head_pose(

                frame

            )

            return {

                "live": result["direction"] == "LEFT",

                "challenge": challenge,

                "result": result

            }

        # ------------------------
        # Look Right
        # ------------------------

        if challenge == "LOOK_RIGHT":

            result = detect_head_pose(

                frame

            )

            return {

                "live": result["direction"] == "RIGHT",

                "challenge": challenge,

                "result": result

            }

        return {

            "live": False,

            "challenge": challenge,

            "result": {}

        }


challenge_engine = ChallengeEngine()