
import json
from pathlib import Path

from machine.controller import FANUCController
from machine.spindle import Spindle
from machine.tools import ToolLibrary


class BatliboiMachine:

    def __init__(self, settings_path=None):

        self.settings = self.load_settings(settings_path)

        self.name = self.settings["machine"]["manufacturer"]

        self.controller_name = self.settings["machine"]["controller"]

        self.controller = FANUCController()

        spindle_settings = self.settings["spindle"]

        self.spindle = Spindle(
            maximum_rpm=spindle_settings["maximum_rpm"]
        )

        self.tool_library = ToolLibrary()

        self.selected_tool = self.tool_library.select_tool(1)

        self.coolant = False

        self.stock_diameter = self.settings["stock"]["default_diameter"]

        self.stock_length = self.settings["stock"]["default_length"]

        self.machine_ready = True

    # -----------------------------------------
    # LOAD MACHINE SETTINGS
    # -----------------------------------------

    def load_settings(self, settings_path=None):

        if settings_path is None:

            settings_path = (
                Path(__file__).resolve().parent.parent
                / "database"
                / "machine_settings.json"
            )

        with open(settings_path, "r", encoding="utf-8") as file:

            return json.load(file)

    # -----------------------------------------
    # TOOL SELECTION
    # -----------------------------------------

    def select_tool(self, number):

        tool = self.tool_library.select_tool(number)

        if tool is None:

            self.controller.alarm = (
                f"TOOL T{number:02d} NOT AVAILABLE"
            )

            return False

        self.selected_tool = tool

        self.controller.alarm = None

        return True

    # -----------------------------------------
    # COOLANT CONTROL
    # -----------------------------------------

    def set_coolant(self, enabled):

        self.coolant = bool(enabled)

    # -----------------------------------------
    # STOCK DIMENSIONS
    # -----------------------------------------

    def set_stock(self, diameter, length):

        if diameter <= 0 or length <= 0:

            raise ValueError(
                "Stock dimensions must be positive"
            )

        self.stock_diameter = float(diameter)

        self.stock_length = float(length)

    # -----------------------------------------
    # SPINDLE UPDATE
    # -----------------------------------------

    def update_spindle(self, delta_time=0.033):

        diameter = self.stock_diameter

        self.spindle.update_speed(
            diameter=diameter,
            override=self.controller.spindle_override
        )

        self.spindle.animate(delta_time)

    # -----------------------------------------
    # EMERGENCY STOP
    # -----------------------------------------

    def emergency_stop(self):

        self.controller.press_button("EMERGENCY STOP")

        self.spindle.stop()

        self.coolant = False

    # -----------------------------------------
    # MACHINE RESET
    # -----------------------------------------

    def reset(self):

        self.controller.press_button("RESET")

        self.spindle.stop()

        self.coolant = False

    # -----------------------------------------
    # MACHINE STATUS
    # -----------------------------------------

    def get_machine_status(self):

        return {

            "machine": self.name,

            "controller_name": self.controller_name,

            "ready": self.machine_ready,

            "stock_diameter": self.stock_diameter,

            "stock_length": self.stock_length,

            "tool": (
                self.selected_tool.name
                if self.selected_tool
                else "NONE"
            ),

            "tool_number": (
                self.selected_tool.number
                if self.selected_tool
                else 0
            ),

            "coolant": self.coolant,

            "spindle": self.spindle.status(),

            "controller": self.controller.status()

        }
