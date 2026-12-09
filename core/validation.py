"""Pre-execution checks for the supported FANUC turning subset.

Commands outside this implemented subset are reported explicitly and are
never allowed to fall through to a different motion implementation.
"""

IMPLEMENTED_G_CODES = {
    0, 1, 4, 18, 20, 21, 28,
    50, 54, 55, 56, 57, 58, 59,
    70, 71, 75, 76, 90, 91, 92, 94, 96, 97, 99,
}

IMPLEMENTED_M_CODES = {0, 1, 2, 3, 4, 5, 7, 8, 9, 30}


def validate_block(block):
    errors = list(block.errors)
    warnings = []
    unsupported = []

    for letter, code in block.commands:
        if letter == "G" and code not in IMPLEMENTED_G_CODES:
            unsupported.append(f"G{code}")
        elif letter == "M" and code not in IMPLEMENTED_M_CODES:
            unsupported.append(f"M{code}")

    if "X" in block.words and block.words["X"] < 0:
        errors.append("Negative X coordinate is outside the supported turning envelope")
    if "F" in block.words and block.words["F"] < 0:
        errors.append("Feed rate cannot be negative")
    if "S" in block.words and block.words["S"] < 0:
        errors.append("Spindle speed cannot be negative")

    warnings.extend(
        f"{command}: command is not implemented; block will not execute"
        for command in unsupported
    )

    return {
        "valid": not errors and not unsupported,
        "errors": errors,
        "warnings": warnings,
        "unsupported": unsupported,
    }
