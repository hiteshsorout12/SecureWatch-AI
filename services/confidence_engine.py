from dataclasses import dataclass


@dataclass
class ConfidenceResult:

    confidence: int

    status: str

    risk: str

    message: str


class ConfidenceEngine:

    def evaluate(

        self,

        face_confidence

    ):

        # -------------------------
        # Confidence = face match only.
        #
        # Mouse/keyboard behavioral scoring used to be blended in here
        # (70% face / 15% mouse / 15% keyboard), but the behavioral
        # profiles were never actually being populated (missing
        # dependency), so similarity() always returned a flat 100 for
        # both - a constant +30 points added to every score, forever.
        # Removed rather than fixed: see owner_monitor.py notes on why
        # the behavioral-tracking approach was dropped rather than
        # repaired.
        #
        # NOTE: because that +30 was previously constant, removing it
        # raises the bar - a face_confidence that used to clear the
        # OWNER threshold (>=90) on its own boosted score may now only
        # reach SUSPICIOUS. Re-tune the thresholds below if genuine
        # owner sessions start getting flagged SUSPICIOUS more than
        # expected.
        # -------------------------

        final = int(face_confidence)

        # -------------------------
        # Decision
        # -------------------------

        if final >= 90:

            return ConfidenceResult(

                confidence=final,

                status="OWNER",

                risk="LOW",

                message="Owner Verified"

            )

        if final >= 70:

            return ConfidenceResult(

                confidence=final,

                status="SUSPICIOUS",

                risk="MEDIUM",

                message="Suspicious User"

            )

        return ConfidenceResult(

            confidence=final,

            status="UNKNOWN",

            risk="HIGH",

            message="Intruder"

        )


confidence_engine = ConfidenceEngine()