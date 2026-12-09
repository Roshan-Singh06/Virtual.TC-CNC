
MODAL_GROUPS = {

    "motion": {
        0: "G00",
        1: "G01",
        2: "G02",
        3: "G03"
    },

    "plane": {
        17: "G17",
        18: "G18",
        19: "G19"
    },

    "units": {
        20: "G20",
        21: "G21"
    },

    "compensation": {
        40: "G40",
        41: "G41",
        42: "G42"
    },

    "feed_mode": {
        94: "G94",
        95: "G95",
        98: "G98",
        99: "G99"
    },

    "spindle_mode": {
        96: "G96",
        97: "G97"
    },

    "work_offset": {
        54: "G54",
        55: "G55",
        56: "G56",
        57: "G57",
        58: "G58",
        59: "G59"
    }
}


def identify_modal_group(g_code):

    for group, commands in MODAL_GROUPS.items():

        if g_code in commands:
            return group

    return None


def get_default_modal_state():

    return {

        "motion": 0,
        "plane": 18,
        "units": 21,
        "compensation": 40,
        "feed_mode": 99,
        "spindle_mode": 97,
        "work_offset": 54

    }


def update_modal_state(state, g_code):

    group = identify_modal_group(g_code)

    if group is not None:
        state[group] = g_code

    return state

