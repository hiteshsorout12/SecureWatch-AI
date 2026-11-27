import math
import time


class MouseProfile:

    def __init__(self):

        self.last_x = None
        self.last_y = None
        self.last_time = None

        self.total_distance = 0

        self.total_speed = 0

        self.samples = 0

        self.clicks = 0

        self.scrolls = 0

    # ----------------------------

    def move(self, x, y):

        now = time.time()

        if self.last_x is not None:

            distance = math.sqrt(

                (x - self.last_x) ** 2 +

                (y - self.last_y) ** 2

            )

            dt = now - self.last_time

            if dt > 0:

                speed = distance / dt

                self.total_speed += speed

                self.total_distance += distance

                self.samples += 1

        self.last_x = x

        self.last_y = y

        self.last_time = now

    # ----------------------------

    def click(self):

        self.clicks += 1

    # ----------------------------

    def scroll(self):

        self.scrolls += 1

    # ----------------------------

    def average_speed(self):

        if self.samples == 0:

            return 0

        return self.total_speed / self.samples

    # ----------------------------

    def statistics(self):

        return {

            "speed": self.average_speed(),

            "distance": self.total_distance,

            "clicks": self.clicks,

            "scrolls": self.scrolls

        }

    # ----------------------------
    # Is Active?
    # ----------------------------

    def is_active(self):

        return (

            self.clicks > 0

            or

            self.scrolls > 0

            or

            self.total_distance > 100

        )


mouse_profile = MouseProfile()