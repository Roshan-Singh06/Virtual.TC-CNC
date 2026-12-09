
class CoordinateSystem:

    def __init__(self):

        self.units = "MM"

        self.absolute = True

        self.x = 0.0
        self.z = 0.0

        self.work_offsets = {

            54: (0.0, 0.0),
            55: (0.0, 0.0),
            56: (0.0, 0.0),
            57: (0.0, 0.0),
            58: (0.0, 0.0),
            59: (0.0, 0.0)

        }

        self.active_offset = 54

    def set_units(self, code):

        if code == 20:
            self.units = "INCH"

        elif code == 21:
            self.units = "MM"

    def set_work_offset(self, code):

        if code in self.work_offsets:
            self.active_offset = code

    def convert_units(self, value):

        if self.units == "INCH":
            return value * 25.4

        return value

    def move_absolute(self, x=None, z=None):

        if x is not None:
            self.x = self.convert_units(x)

        if z is not None:
            self.z = self.convert_units(z)

    def move_incremental(self, u=None, w=None):

        if u is not None:
            self.x += self.convert_units(u)

        if w is not None:
            self.z += self.convert_units(w)

    def position(self):

        return {

            "X": self.x,
            "Z": self.z

        }

    def reset(self):

        self.x = 0.0
        self.z = 0.0

