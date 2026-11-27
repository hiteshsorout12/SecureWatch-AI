from face_recognition_module.recognizer import (
    recognize_face
)

from verification.verification_result import (
    VerificationResult
)


def verify_owner(photo_path):

    try:

        result = recognize_face(
            photo_path
        )

        if result["owner"]:

            print(
                f"✅ OWNER VERIFIED ({result['confidence']}%)"
            )

            return VerificationResult(

                status="OWNER",

                confidence=result["confidence"],

                photo=photo_path,

                risk="LOW",

                message=f"Owner Verified ({result['confidence']}%)"

            )

        print(
            f"🚨 UNKNOWN PERSON ({result['confidence']}%)"
        )

        return VerificationResult(

            status="UNKNOWN",

            confidence=result["confidence"],

            photo=photo_path,

            risk="HIGH",

            message=f"Unknown Person ({result['confidence']}%)"

        )

    except Exception as e:

        print(
            "Verification Error:",
            e
        )

        return VerificationResult(

            status="ERROR",

            confidence=0,

            photo=None,

            risk="HIGH",

            message=str(e)

        )