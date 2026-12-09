
import math


class Spindle:

    def __init__(self, maximum_rpm=2000):

        self.maximum_rpm = maximum_rpm

        self.command_rpm = 0.0

        self.actual_rpm = 0.0

        self.surface_speed = 0.0

        self.direction = "STOP"

        self.css_enabled = False

        self.running = False

        self.angle = 0.0

    def start_clockwise(self):

        self.direction = "CW"
        self.running = True

    def start_counterclockwise(self):

        self.direction = "CCW"
        self.running = True

    def stop(self):

        self.direction = "STOP"
        self.running = False
        self.actual_rpm = 0.0

    def set_rpm(self, rpm):

        self.command_rpm = max(0.0, float(rpm))

        self.css_enabled = False

        self.update_speed()

    def set_surface_speed(self, speed):

        self.surface_speed = max(
            0.0, float(speed)
        )

        self.css_enabled = True

    def update_speed(
        self,
        diameter=None,
        override=100
    ):

        if not self.running:

            self.actual_rpm = 0.0

            return 0.0

        if self.css_enabled:

            if diameter is None or diameter <= 0:

                rpm = 0.0

            else:

                rpm = (
                    1000.0 * self.surface_speed
                    / (math.pi * diameter)
                )

        else:

            rpm = self.command_rpm

        rpm = min(rpm, self.maximum_rpm)

        rpm *= max(0.0, override) / 100.0

        self.actual_rpm = rpm

        return self.actual_rpm

    def animate(self, delta_time):

        if not self.running:
            return

        direction = 1 if self.direction == "CW" else -1

        self.angle += (
            direction *
            self.actual_rpm *
            2.0 * math.pi *
            delta_time / 60.0
        )

        self.angle %= 2.0 * math.pi

    def status(self):

        return {

            "rpm": round(self.actual_rpm, 2),

            "command_rpm": self.command_rpm,

            "direction": self.direction,

            "running": self.running,

            "css": self.css_enabled,

            "angle": self.angle

        }

