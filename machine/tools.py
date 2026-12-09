
class CuttingTool:

    def __init__(
        self,
        number=1,
        offset=1,
        name="External Turning Tool",
        nose_radius=0.8,
        insert_angle=80,
        tool_type="OD"
    ):

        self.number = number
        self.offset = offset
        self.name = name
        self.nose_radius = nose_radius
        self.insert_angle = insert_angle
        self.tool_type = tool_type

        self.x = 0.0
        self.z = 0.0

    def move_to(self, x, z):

        self.x = float(x)
        self.z = float(z)

    def get_position(self):

        return {
            "X": self.x,
            "Z": self.z
        }


class ToolLibrary:

    def __init__(self):

        self.tools = {}

        self.load_defaults()

    def load_defaults(self):

        self.add_tool(
            CuttingTool(
                1, 1, "External Turning Tool",
                0.8, 80, "OD"
            )
        )

        self.add_tool(
            CuttingTool(
                2, 2, "Facing Tool",
                0.4, 90, "FACING"
            )
        )

        self.add_tool(
            CuttingTool(
                3, 3, "Grooving Tool",
                0.2, 90, "GROOVING"
            )
        )

        self.add_tool(
            CuttingTool(
                4, 4, "Threading Tool",
                0.1, 60, "THREADING"
            )
        )

        self.add_tool(
            CuttingTool(
                5, 5, "Boring Tool",
                0.4, 90, "BORING"
            )
        )

    def add_tool(self, tool):

        self.tools[tool.number] = tool

    def select_tool(self, number):

        return self.tools.get(int(number))

    def get_all_tools(self):

        return list(self.tools.values())

