
SUPPORTED_G_CODES = {

    0, 1, 2, 3, 4,
    20, 21, 28, 32,
    40, 41, 42,
    50, 54, 55, 56, 57, 58, 59,
    70, 71, 72, 73, 74, 75, 76,
    90, 92, 94, 96, 97, 98, 99

}

SUPPORTED_M_CODES = {

    0, 1, 2, 3, 4, 5,
    7, 8, 9, 30

}


def validate_block(block):

    errors = list(block.errors)

    warnings = []

    for letter, code in block.commands:

        if letter == "G" and code not in SUPPORTED_G_CODES:

            warnings.append(
                f"G{code}: Unsupported or unimplemented command"
            )

        elif letter == "M" and code not in SUPPORTED_M_CODES:

            warnings.append(
                f"M{code}: Machine-specific or unsupported command"
            )

    if "X" in block.words and block.words["X"] < 0:

        errors.append(
            "Negative X coordinate requires verification"
        )

    if "F" in block.words and block.words["F"] < 0:

        errors.append(
            "Feed rate cannot be negative"
        )

    if "S" in block.words and block.words["S"] < 0:

        errors.append(
            "Spindle speed cannot be negative"
        )

    return {

        "valid": len(errors) == 0,

        "errors": errors,

        "warnings": warnings

    }

