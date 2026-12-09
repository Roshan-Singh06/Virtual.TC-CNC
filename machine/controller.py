
class FANUCController:

    MODES = [
        "EDIT",
        "AUTO",
        "MDI",
        "JOG",
        "HANDLE",
        "ZERO RETURN"
    ]

    def __init__(self):

        self.mode = "EDIT"

        self.power_on = True

        self.emergency_stop = False

        self.cycle_running = False

        self.cycle_paused = False

        self.single_block = False

        self.optional_stop = False

        self.block_skip = False

        self.dry_run = False

        self.feed_hold = False

        self.feed_override = 100

        self.spindle_override = 100

        self.screen = "POS"

        self.alarm = None

        self.message = "SYSTEM READY"

        self.edit_enabled = True

    def select_mode(self, mode):

        mode = mode.upper()

        if mode not in self.MODES:

            self.message = "INVALID MODE"

            return False

        if self.emergency_stop:

            self.message = "EMERGENCY STOP ACTIVE"

            return False

        self.mode = mode

        self.message = f"{mode} MODE SELECTED"

        return True

    def press_button(self, button):

        button = button.upper()

        if button == "EMERGENCY STOP":

            self.emergency_stop = True

            self.cycle_running = False

            self.message = "EMERGENCY STOP"

            return

        if button == "RESET":

            self.cycle_running = False

            self.cycle_paused = False

            self.feed_hold = False

            self.alarm = None

            self.message = "RESET"

            return

        if self.emergency_stop:

            self.message = "RESET REQUIRED"

            return

        if button == "CYCLE START":

            if self.mode != "AUTO":

                self.message = "SELECT AUTO MODE"

                return

            self.cycle_running = True

            self.cycle_paused = False

            self.message = "CYCLE RUNNING"

        elif button == "CYCLE STOP":

            self.cycle_running = False

            self.cycle_paused = False

            self.message = "CYCLE STOPPED"

        elif button == "FEED HOLD":

            self.feed_hold = True

            self.cycle_paused = True

            self.message = "FEED HOLD"

        elif button == "SINGLE BLOCK":

            self.single_block = not self.single_block

            self.message = (
                "SINGLE BLOCK ON"
                if self.single_block
                else "SINGLE BLOCK OFF"
            )

        elif button == "OPTIONAL STOP":

            self.optional_stop = not self.optional_stop

        elif button == "BLOCK SKIP":

            self.block_skip = not self.block_skip

        elif button == "DRY RUN":

            self.dry_run = not self.dry_run

        elif button in (
            "POS",
            "PROG",
            "OFFSET",
            "SYSTEM",
            "MESSAGE",
            "ALARM"
        ):

            self.screen = button

            self.message = f"{button} SCREEN"

    def set_feed_override(self, value):

        self.feed_override = max(
            0, min(150, int(value))
        )

    def set_spindle_override(self, value):

        self.spindle_override = max(
            50, min(150, int(value))
        )

    def release_emergency_stop(self):

        self.emergency_stop = False

        self.message = "EMERGENCY STOP RELEASED"

    def status(self):

        return {

            "mode": self.mode,

            "power": self.power_on,

            "emergency_stop": self.emergency_stop,

            "cycle_running": self.cycle_running,

            "cycle_paused": self.cycle_paused,

            "single_block": self.single_block,

            "feed_hold": self.feed_hold,

            "optional_stop": self.optional_stop,

            "block_skip": self.block_skip,

            "dry_run": self.dry_run,

            "feed_override": self.feed_override,

            "spindle_override": self.spindle_override,

            "screen": self.screen,

            "alarm": self.alarm,

            "message": self.message

        }

