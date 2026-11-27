class TrustEngine:

    def __init__(self):

        self.max_trust = 100

        self.min_trust = 0

        self.trust = 100

    # ----------------------------------
    # Current Trust
    # ----------------------------------

    def score(self):

        return self.trust

    # ----------------------------------
    # Reset Session
    # ----------------------------------

    def reset(self):

        self.trust = 100

        print(
            f"🟢 Trust Reset: {self.trust}%"
        )

    # ----------------------------------
    # Owner Verified
    # ----------------------------------

    def owner_verified(self):

        self.trust = min(

            self.max_trust,

            self.trust + 5

        )

        print(
            f"✅ Trust Increased: {self.trust}%"
        )

    # ----------------------------------
    # Suspicious Behaviour
    # ----------------------------------

    def suspicious(self):

        self.trust = max(

            self.min_trust,

            self.trust - 10

        )

        print(
            f"⚠ Trust Reduced: {self.trust}%"
        )

    # ----------------------------------
    # Camera Hidden
    # ----------------------------------

    def no_face(self):

        self.trust = max(

            self.min_trust,

            self.trust - 5

        )

        print(
            f"👤 Trust Reduced: {self.trust}%"
        )

    # ----------------------------------
    # Unknown Person
    # ----------------------------------

    def intruder(self):

        self.trust = max(

            self.min_trust,

            self.trust - 50

        )

        print(
            f"🚨 Trust Reduced: {self.trust}%"
        )

    # ----------------------------------
    # Emergency?
    # ----------------------------------

    def emergency(self):

        return self.trust <= 20


trust_engine = TrustEngine()