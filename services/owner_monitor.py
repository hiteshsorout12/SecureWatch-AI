import threading
import time

from remote.capture_action import capture_photo
from verification.current_user_verifier import verify_current_user
from services.trust_engine import trust_engine
from verification.liveness_verifier import verify_liveness


class OwnerMonitor:

    def __init__(self):

        self.running = False

        self.thread = None

        # ----------------------------------
        # Adaptive Verification Timer
        # ----------------------------------

        # Current verification interval
        self.verify_interval = 300

        # Maximum interval
        self.max_interval = 600

        # Increase after each successful verification
        self.interval_step = 30

        # Last successful verification
        self.last_verified = time.time()

        self.no_face_count = 0

    # ----------------------------------
    # Start Monitoring
    # ----------------------------------

    def start(self):

        if self.running:

            return

        self.running = True

        self.last_verified = time.time()

        trust_engine.reset()

        self.thread = threading.Thread(

            target=self.monitor,

            daemon=True

        )

        self.thread.start()

        print("Owner Monitor Started")

    # ----------------------------------
    # Stop Monitoring
    # ----------------------------------

    def stop(self):

        if not self.running:

            return

        self.running = False

        print("Owner Monitor Stopped")

    # ----------------------------------
    # Successful Verification
    # ----------------------------------

    def verification_success(self):

        self.last_verified = time.time()

        self.verify_interval = min(

            self.verify_interval +

            self.interval_step,

            self.max_interval

        )

        print(

            f"Next Verification: {self.verify_interval} seconds"

        )


    # ----------------------------------
    # Suspicious Behaviour
    # ----------------------------------

    def suspicious(self):

        self.verify_interval = 30

        self.last_verified = time.time()

        print(

            "Verification interval reset to 30 seconds."

        )


    # ----------------------------------
    # Intruder
    # ----------------------------------

    def intruder(self):

        self.verify_interval = 30

        self.stop()

        self.trigger_security()

    # ----------------------------------
    # Should Verify?
    # ----------------------------------

    def should_verify(self):
        return (
            time.time()
            -
            self.last_verified
        ) >= self.verify_interval

    # ----------------------------------
    # Verify Immediately
    # ----------------------------------

    def verify_now(self):
        if not self.running:
            return
        if not self.should_verify():

            return

        print("Activity Triggered Verification")

        # ------------------------------
        # Liveness Verification
        # ------------------------------
        
        if trust_engine.score() < 70:

            if not verify_liveness():

                print("Spoof Attack Detected")

                trust_engine.intruder()

                print(
                    f"Current Trust: {trust_engine.score()}%"
                )

                if trust_engine.emergency():

                    self.intruder()

            return

        # ------------------------------
        # Identity Verification
        # ------------------------------

        result = verify_current_user()

        if result is None:

            return

        # ----------------------------------
        # OWNER
        # ----------------------------------

        if result.status == "OWNER":

            print(
                f"Owner Verified ({result.confidence}%)"
            )

            self.no_face_count = 0

            self.verification_success()

            trust_engine.owner_verified()

            print(
                f"Current Trust: {trust_engine.score()}%"
            )
            return

        # ----------------------------------
        # SUSPICIOUS
        # ----------------------------------

        if result.status == "SUSPICIOUS":

            print(
                f"Suspicious User ({result.confidence}%)"
            )

            self.no_face_count = 0

            self.suspicious()

            trust_engine.suspicious()

            print(
                f"Current Trust: {trust_engine.score()}%"
            )

            return

        # ----------------------------------
        # NO FACE
        # ----------------------------------

        if result.status == "NO_FACE":

            self.no_face_count += 1

            print(
                f"No Face ({self.no_face_count}/3)"
            )

            if self.no_face_count >= 3:

                # No behavioral signal is available to tell "camera
                # physically obstructed while still in use" apart from
                # "nobody's here" - treat 3 consecutive no-face reads
                # as suspicious on its own.
                print(
                    "No Face For 3 Checks - Treating As Suspicious"
                )

                self.no_face_count = 0

                trust_engine.no_face()

                print(
                    f"Current Trust: {trust_engine.score()}%"
                )

                if trust_engine.emergency():

                    self.intruder()

                else:

                    print(
                        "Monitoring Continues"
                    )

            return

        # ----------------------------------
        # ERROR
        # ----------------------------------

        if result.status == "ERROR":

            print(
                f"Verification Error: {result.message}"
            )

            return

        # ----------------------------------
        # UNKNOWN / INTRUDER
        # ----------------------------------

        print(
            f"Intruder Detected ({result.confidence}%)"
        )

        self.no_face_count = 0

        trust_engine.intruder()

        print(
            f"Current Trust: {trust_engine.score()}%"
        )

        if trust_engine.emergency():

            self.intruder()

        else:

            print(
                "Trust Reduced - Monitoring Continues"
            )

    # ----------------------------------
    # Monitoring Loop
    # ----------------------------------

    def monitor(self):

        while self.running:

            time.sleep(1)

            if not self.running:

                break

            # Wait until next verification interval
            if not self.should_verify():

                continue

            print("\n Periodic Owner Verification...")

            # ------------------------------
            # Liveness Verification
            # ------------------------------

            if trust_engine.score() < 70:

                if not verify_liveness():

                    print("Spoof Attack Detected")

                    trust_engine.intruder()

                    print(
                        f"Current Trust: {trust_engine.score()}%"
                    )
                    if trust_engine.emergency():

                        self.intruder()

                    break

                continue

            # ------------------------------
            # Identity Verification
            # ------------------------------

            result = verify_current_user()

            if result is None:

                continue

            # ----------------------------------
            # OWNER
            # ----------------------------------

            if result.status == "OWNER":

                print(
                    f"Owner Still Present ({result.confidence}%)"
                )

                self.no_face_count = 0

                self.verification_success()

                trust_engine.owner_verified()

                print(
                   f"Current Trust: {trust_engine.score()}%"
                )

                continue

            # ----------------------------------
            # SUSPICIOUS
            # ----------------------------------

            if result.status == "SUSPICIOUS":

                print(
                    f"Suspicious User ({result.confidence}%)"
                )

                self.no_face_count = 0

                self.suspicious()

                trust_engine.suspicious()

                print(
                    f"Current Trust: {trust_engine.score()}%"
                )

                continue

            # ----------------------------------
            # NO FACE
            # ----------------------------------

            if result.status == "NO_FACE":

                self.no_face_count += 1

                print(
                    f"No Face ({self.no_face_count}/3)"
                )

                if self.no_face_count >= 3:

                    # No behavioral signal is available to tell
                    # "camera physically obstructed while still in
                    # use" apart from "nobody's here" - treat 3
                    # consecutive no-face reads as suspicious on
                    # its own.
                    print(
                        "No Face For 3 Checks - Treating As Suspicious"
                    )

                    self.no_face_count = 0

                    trust_engine.no_face()

                    print(
                        f"Current Trust: {trust_engine.score()}%"
                    )

                    if trust_engine.emergency():

                        self.intruder()

                        break

                continue

            # ----------------------------------
            # ERROR
            # ----------------------------------

            if result.status == "ERROR":

                print(
                    f"Verification Error: {result.message}"
                )

                continue

            # ----------------------------------
            # UNKNOWN
            # ----------------------------------

            print(
                f"Unknown User ({result.confidence}%)"
            )

            self.no_face_count = 0

            trust_engine.intruder()

            print(
                f"Current Trust: {trust_engine.score()}%"
            )

            if trust_engine.emergency():

                self.intruder()

                break

    # ----------------------------------
    # Trigger Security
    # ----------------------------------

    def trigger_security(self):

        print("Starting Intruder Workflow")

        threading.Thread(

            target=capture_photo,

            daemon=True

        ).start()


owner_monitor = OwnerMonitor()