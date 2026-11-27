import time

from camera.camera_manager import camera_manager

from face_recognition_module.recognizer import recognize_frame

from verification.verification_result import VerificationResult

from services.confidence_engine import confidence_engine


def verify_current_user():

    camera_manager.start()

    try:

        # ----------------------------------
        # Flush old frames
        # ----------------------------------

        for _ in range(10):

            camera_manager.get_frame()

            time.sleep(0.03)

        confidences = []

        owner_votes = 0

        no_face = 0

        total_frames = 5

        # ----------------------------------
        # Capture Frames
        # ----------------------------------

        for _ in range(total_frames):

            frame = camera_manager.get_frame()

            if frame is None:

                time.sleep(0.2)

                continue

            result = recognize_frame(frame)

            print(result)

            if result["confidence"] == 0:

                no_face += 1

                time.sleep(0.2)

                continue

            confidences.append(

                result["confidence"]

            )

            if result["owner"]:

                owner_votes += 1

            time.sleep(0.2)

        # ----------------------------------
        # No Face
        # ----------------------------------

        if len(confidences) == 0:

            return VerificationResult(

                status="NO_FACE",

                confidence=0,

                photo=None,

                risk="LOW",

                message="No Face"

            )
        # ----------------
        # Face Missing
        # ----------------

        if no_face >= 2:

            print("👤 Face Missing")

            return VerificationResult(

                status="NO_FACE",

                confidence=0,

                photo=None,

                risk="MEDIUM",

                message="Face Not Visible"

            )

        # ----------------------------------
        # Face Confidence
        # ----------------------------------

        face_confidence = int(

            sum(confidences)

            /

            len(confidences)

        )

        print(

            f"Face Confidence Samples: {confidences}"

        )

        print(

            f"Average Face Confidence: {face_confidence}%"

        )

        # ----------------------------------
        # AI Decision
        # ----------------------------------

        decision = confidence_engine.evaluate(

            face_confidence=face_confidence

        )

        print(

            f"Final Confidence: {decision.confidence}%"

        )

        # ----------------------------------
        # Require 4/5 owner frames
        # ----------------------------------

        if owner_votes < 4:

            return VerificationResult(

                status="UNKNOWN",

                confidence=decision.confidence,

                photo=None,

                risk="HIGH",

                message="Unknown User"

            )

        return VerificationResult(

            status=decision.status,

            confidence=decision.confidence,

            photo=None,

            risk=decision.risk,

            message=decision.message

        )

    except Exception as e:

        print(e)

        return VerificationResult(

            status="ERROR",

            confidence=0,

            photo=None,

            risk="HIGH",

            message=str(e)

        )

    finally:

        camera_manager.stop()