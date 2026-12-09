
from core.parser import parse_program, validate_addresses
from core.validation import validate_block
from core.modal_groups import (
    get_default_modal_state,
    update_modal_state
)

from core.coordinate_system import CoordinateSystem

from core.canned_cycles import (
    Motion,
    get_profile,
    generate_g71,
    generate_g70,
    generate_g94,
    generate_g92,
    generate_g76,
    generate_g75
)


class FANUCInterpreter:

    def __init__(self, settings=None):

        self.settings = settings or {}

        self.reset()

    def reset(self):

        self.blocks = []

        self.block_index = 0

        self.modal = get_default_modal_state()

        self.coordinates = CoordinateSystem()

        self.motions = []

        self.messages = []

        self.errors = []

        self.warnings = []

        self.spindle = {

            "rpm": 0.0,
            "command_speed": 0.0,
            "css": False,
            "direction": "STOP",
            "maximum_rpm": 2000.0

        }

        self.feed = 0.0

        self.tool = {

            "number": 0,
            "offset": 0

        }

        self.coolant = False

        self.program_running = False

        self.program_complete = False

        self.absolute = True

        self.unit_scale = 1.0

        self.g71_first = None

        self.g71_second = None

        self.g71_executed = set()

        self.g92_data = None

        self.g76_data = None

        self.current_cycle = None

        self.dwell = 0.0

        self.spindle_override = 100

        self.feed_override = 100

        self.diameter_mode = self.settings.get(
            "diameter_mode", True
        )

        self.max_rpm = self.settings.get(
            "maximum_rpm", 2000
        )

        self.machine_limits = self.settings.get(
            "machine_limits",
            {"x_min": 0, "x_max": 300,
             "z_min": -500, "z_max": 100}
        )

    def load_program(self, program):

        self.reset()

        self.blocks = parse_program(program)

        if not self.blocks:

            self.errors.append("No program blocks found")

            return False

        self.program_running = True

        self.program_complete = False

        self.messages.append("Program loaded successfully")

        return True

    def add_motion(
        self,
        x,
        z,
        mode="G01",
        cutting=False,
        description="Normal movement",
        cycle="NORMAL"
    ):

        limits = self.machine_limits

        if not (
            limits["x_min"] <= x <= limits["x_max"]
        ):

            self.errors.append(
                f"X-axis limit exceeded: {x}"
            )

            return

        if not (
            limits["z_min"] <= z <= limits["z_max"]
        ):

            self.errors.append(
                f"Z-axis limit exceeded: {z}"
            )

            return

        motion = Motion(
            x=float(x),
            z=float(z),
            mode=mode,
            feed=self.feed,
            description=description,
            cutting=cutting,
            cycle=cycle
        )

        self.motions.append(motion)

        self.coordinates.x = float(x)

        self.coordinates.z = float(z)

    def calculate_rpm(self):

        if self.spindle["direction"] == "STOP":

            return 0.0

        if self.spindle["css"]:

            diameter = abs(self.coordinates.x)

            if diameter <= 0:
                return 0.0

            # Vc in m/min, D in mm.
            rpm = (
                1000.0 * self.spindle["command_speed"]
                / (3.141592653589793 * diameter)
            )

        else:

            rpm = self.spindle["command_speed"]

        rpm = min(
            rpm,
            self.spindle["maximum_rpm"]
        )

        rpm *= self.spindle_override / 100.0

        return max(0.0, rpm)

    def apply_spindle(self, commands, words):

        if "S" in words:

            self.spindle["command_speed"] = float(
                words["S"]
            )

        for letter, code in commands:

            if letter != "M":
                continue

            if code == 3:

                self.spindle["direction"] = "CW"

            elif code == 4:

                self.spindle["direction"] = "CCW"

            elif code == 5:

                self.spindle["direction"] = "STOP"

        self.spindle["rpm"] = self.calculate_rpm()

    def apply_modal_commands(self, commands):

        for letter, code in commands:

            if letter != "G":
                continue

            update_modal_state(self.modal, code)

            if code in (20, 21):

                self.coordinates.set_units(code)

                self.unit_scale = (
                    25.4 if code == 20 else 1.0
                )

            elif code in (54, 55, 56, 57, 58, 59):

                self.coordinates.set_work_offset(code)

            elif code == 90:

                self.absolute = True

            elif code == 91:

                self.absolute = False

            elif code == 50:

                pass

            elif code == 96:

                self.spindle["css"] = True

            elif code == 97:

                self.spindle["css"] = False

    def get_target(self, words):

        x = self.coordinates.x
        z = self.coordinates.z

        if "X" in words:

            value = float(words["X"]) * self.unit_scale

            if self.absolute:
                x = value
            else:
                x += value

        if "Z" in words:

            value = float(words["Z"]) * self.unit_scale

            if self.absolute:
                z = value
            else:
                z += value

        if "U" in words:

            x += float(words["U"]) * self.unit_scale

        if "W" in words:

            z += float(words["W"]) * self.unit_scale

        return x, z

    def execute_g28(self, words):

        # Simplified two-axis reference return.
        # Intermediate reference movement is not modeled.
        self.add_motion(
            self.coordinates.x,
            self.coordinates.z,
            "G00",
            False,
            "G28 reference return",
            "G28"
        )

        self.add_motion(
            0.0,
            0.0,
            "G00",
            False,
            "Simulated machine reference",
            "G28"
        )

    def execute_g71(self):

        first = self.g71_first
        second = self.g71_second

        if first is None or second is None:

            self.warnings.append(
                "G71 requires both cycle blocks"
            )

            return

        p = second.get("P")
        q = second.get("Q")

        if p is None or q is None:

            self.errors.append(
                "G71 requires P and Q profile block numbers"
            )

            return

        profile = get_profile(
            self.blocks,
            int(p),
            int(q)
        )

        if not profile:

            self.errors.append(
                "G71 profile could not be extracted"
            )

            return

        depth = abs(first.get("U", 0)) * self.unit_scale

        retract = abs(first.get("R", 0)) * self.unit_scale

        finish_x = second.get("U", 0) * self.unit_scale

        finish_z = second.get("W", 0) * self.unit_scale

        feed = second.get("F", self.feed)

        start_x = self.coordinates.x
        start_z = self.coordinates.z

        result = generate_g71(
            start_x=start_x,
            start_z=start_z,
            profile=profile,
            depth=depth,
            retract=retract,
            finish_x=finish_x,
            finish_z=finish_z,
            feed=feed,
            diameter_mode=self.diameter_mode
        )

        self.warnings.extend(result.warnings)

        self.errors.extend(result.errors)

        self.motions.extend(result.motions)

        if result.motions:

            last = result.motions[-1]

            self.coordinates.x = last.x
            self.coordinates.z = last.z

    def execute_g70(self, words):

        p = words.get("P")
        q = words.get("Q")

        if p is None or q is None:

            self.errors.append(
                "G70 requires P and Q profile numbers"
            )

            return

        profile = get_profile(
            self.blocks,
            int(p),
            int(q)
        )

        if not profile:

            self.errors.append(
                "G70 profile not found"
            )

            return

        resolved = []

        x = self.coordinates.x
        z = self.coordinates.z

        for point in profile:

            if point["x"] is not None:
                x = float(point["x"]) * self.unit_scale

            if point["z"] is not None:
                z = float(point["z"]) * self.unit_scale

            resolved.append({

                "x": x,
                "z": z,
                "mode": point["mode"] or "G01"

            })

        result = generate_g70(
            resolved,
            self.feed
        )

        self.warnings.extend(result.warnings)

        self.errors.extend(result.errors)

        self.motions.extend(result.motions)

        if result.motions:

            self.coordinates.x = result.motions[-1].x
            self.coordinates.z = result.motions[-1].z

    def execute_block(self, block):

        if block is None:
            return

        validate_addresses(block)
        validation = validate_block(block)

        if validation["errors"]:
            self.errors.extend(
                f"Block {block.line_number}: {error}"
                for error in validation["errors"]
            )
            self.program_running = False
            self.messages.append(
                f"Execution halted at block {block.line_number}: validation error"
            )
            return

        if validation["warnings"]:
            self.warnings.extend(
                f"Block {block.line_number}: {warning}"
                for warning in validation["warnings"]
            )

        if validation["unsupported"]:
            self.program_running = False
            self.messages.append(
                f"Execution halted at block {block.line_number}: unsupported command"
            )
            return

        words = block.words

        commands = block.commands

        if "F" in words:

            self.feed = float(words["F"]) * self.unit_scale

        if "S" in words:

            self.spindle["command_speed"] = float(
                words["S"]
            )

        self.apply_modal_commands(commands)

        self.apply_spindle(commands, words)

        # Tool selection T0101.
        if "T" in words:

            tool_code = str(int(words["T"])).zfill(4)

            self.tool["number"] = int(tool_code[:2])

            self.tool["offset"] = int(tool_code[2:4])

        # G50 maximum spindle RPM.
        if any(
            letter == "G" and code == 50
            for letter, code in commands
        ):

            if "S" in words:

                self.spindle["maximum_rpm"] = float(
                    words["S"]
                )

        # Coolant commands.
        for letter, code in commands:

            if letter == "M":

                if code in (7, 8):
                    self.coolant = True

                elif code == 9:
                    self.coolant = False

                elif code in (0, 1):
                    self.program_running = False
                    self.messages.append(
                        "Program stopped by M code"
                    )

                elif code in (2, 30):
                    self.program_complete = True
                    self.program_running = False
                    self.messages.append(
                        "Program completed"
                    )

        if self.program_complete:
            return

        # G71 first block.
        if any(
            letter == "G" and code == 71
            for letter, code in commands
        ):

            if "P" in words:

                self.g71_second = words.copy()

                if self.block_index not in self.g71_executed:

                    self.execute_g71()

                    self.g71_executed.add(
                        self.block_index
                    )

            else:

                self.g71_first = words.copy()

            return

        # G70 finishing cycle.
        if any(
            letter == "G" and code == 70
            for letter, code in commands
        ):

            self.execute_g70(words)
            return

        # G92 threading cycle.
        if any(
            letter == "G" and code == 92
            for letter, code in commands
        ):

            x, z = self.get_target(words)

            result = generate_g92(
                self.coordinates.x,
                self.coordinates.z,
                x,
                z,
                float(words.get("F", 1.0)),
                int(words.get("PASSES", 1))
            )

            self.motions.extend(result.motions)

            self.warnings.extend(result.warnings)

            self.errors.extend(result.errors)

            return

        # G76 threading cycle.
        if any(
            letter == "G" and code == 76
            for letter, code in commands
        ):

            x, z = self.get_target(words)

            result = generate_g76(
                self.coordinates.x,
                self.coordinates.z,
                x,
                z,
                float(words.get("F", 1.0))
            )

            self.motions.extend(result.motions)

            self.warnings.extend(result.warnings)

            self.errors.extend(result.errors)

            return

        # G75 grooving.
        if any(
            letter == "G" and code == 75
            for letter, code in commands
        ):

            x, z = self.get_target(words)

            result = generate_g75(
                self.coordinates.x,
                self.coordinates.z,
                x,
                z,
                abs(words.get("R", 1.0)),
                0.2,
                self.feed
            )

            self.motions.extend(result.motions)

            self.warnings.extend(result.warnings)

            self.errors.extend(result.errors)

            return

        # G94 facing.
        if any(
            letter == "G" and code == 94
            for letter, code in commands
        ):

            x, z = self.get_target(words)

            result = generate_g94(
                self.coordinates.x,
                self.coordinates.z,
                x,
                z,
                abs(words.get("R", 0.5)),
                self.feed
            )

            self.motions.extend(result.motions)

            self.warnings.extend(result.warnings)

            self.errors.extend(result.errors)

            return

        # G28 reference return.
        if any(
            letter == "G" and code == 28
            for letter, code in commands
        ):

            self.execute_g28(words)
            return

        # G04 dwell.
        if any(
            letter == "G" and code == 4
            for letter, code in commands
        ):

            self.dwell = float(
                words.get("X", words.get("P", 0))
            )

            self.messages.append(
                f"Dwell requested: {self.dwell}"
            )

            return

        # Standard motion.
        motion_codes = [

            code for letter, code in commands
            if letter == "G" and code in (0, 1, 2, 3)

        ]

        if motion_codes:

            self.modal["motion"] = motion_codes[-1]

        has_axis = any(
            key in words
            for key in ("X", "Z", "U", "W")
        )

        if not has_axis:
            self.spindle["rpm"] = self.calculate_rpm()
            return

        x, z = self.get_target(words)

        mode = f"G{int(self.modal['motion']):02d}"

        cutting = mode != "G00"

        self.add_motion(
            x,
            z,
            mode,
            cutting,
            f"{mode} programmed movement"
        )

        self.spindle["rpm"] = self.calculate_rpm()

    def execute_next(self):

        if self.program_complete:
            return False

        if self.block_index >= len(self.blocks):

            self.program_complete = True
            self.program_running = False

            return False

        block = self.blocks[self.block_index]

        self.execute_block(block)

        self.block_index += 1

        return True

    def execute_all(self):

        self.program_running = True

        safety_counter = 0

        while (
            self.block_index < len(self.blocks)
            and not self.program_complete
            and self.program_running
        ):

            self.execute_next()

            safety_counter += 1

            if safety_counter > 100000:

                self.errors.append(
                    "Execution safety limit reached"
                )

                self.program_running = False

                break

        if self.block_index >= len(self.blocks):

            self.program_complete = True

            self.program_running = False

    def get_status(self):

        return {

            "block": self.block_index,

            "total_blocks": len(self.blocks),

            "x": round(self.coordinates.x, 3),

            "z": round(self.coordinates.z, 3),

            "feed": self.feed,

            "rpm": round(self.spindle["rpm"], 2),

            "spindle_direction": self.spindle["direction"],

            "coolant": self.coolant,

            "tool": self.tool["number"],

            "offset": self.tool["offset"],

            "units": self.coordinates.units,

            "motion": self.modal["motion"],

            "running": self.program_running,

            "complete": self.program_complete,

            "errors": self.errors,

            "warnings": self.warnings,

            "messages": self.messages

        }

