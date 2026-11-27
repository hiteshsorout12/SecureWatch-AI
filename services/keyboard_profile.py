import time


class KeyboardProfile:

    def __init__(self):

        self.last_key_time = None

        self.total_interval = 0

        self.samples = 0

        self.total_keys = 0

    # ----------------------------
    # Key Press
    # ----------------------------

    def key_pressed(self):

        now = time.time()

        if self.last_key_time is not None:

            interval = now - self.last_key_time

            self.total_interval += interval

            self.samples += 1

        self.last_key_time = now

        self.total_keys += 1

    # ----------------------------
    # Average Interval
    # ----------------------------

    def average_interval(self):

        if self.samples == 0:

            return 0

        return self.total_interval / self.samples

    # ----------------------------
    # Statistics
    # ----------------------------

    def statistics(self):

        return {

            "interval": self.average_interval(),

            "keys": self.total_keys

        }

    # ----------------------------
    # Is Active?
    # ----------------------------

    def is_active(self):

        return self.total_keys > 5

    # ----------------------------
    # Reset
    # ----------------------------

    def reset(self):

        self.last_key_time = None

        self.total_interval = 0

        self.samples = 0

        self.total_keys = 0


keyboard_profile = KeyboardProfile()