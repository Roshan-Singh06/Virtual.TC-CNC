
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Motion:
    x: float
    z: float
    mode: str = "G01"
    feed: float = 0.0
    description: str = "Linear movement"
    cutting: bool = False
    cycle: str = "NORMAL"


@dataclass
class CycleResult:
    motions: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    errors: list = field(default_factory=list)


def get_profile(blocks, p_number, q_number):
    """Extract a profile between N-numbered blocks."""

    profile = []
    active = False

    for block in blocks:

        n_value = block.words.get("N")

        if n_value == p_number:
            active = True

        if not active:
            continue

        if "X" in block.words or "Z" in block.words:
            profile.append({
                "x": block.words.get("X"),
                "z": block.words.get("Z"),
                "mode": next(
                    (
                        f"G{int(code):02d}"
                        for letter, code in block.commands
                        if letter == "G" and code in (0, 1, 2, 3)
                    ),
                    None
                ),
                "i": block.words.get("I"),
                "k": block.words.get("K"),
                "r": block.words.get("R")
            })

        if n_value == q_number:
            break

    return profile


def resolve_profile(profile, start_x, start_z):

    resolved = []

    x = start_x
    z = start_z
    mode = "G01"

    for point in profile:

        if point["mode"]:
            mode = point["mode"]

        if point["x"] is not None:
            x = float(point["x"])

        if point["z"] is not None:
            z = float(point["z"])

        resolved.append({
            "x": x,
            "z": z,
            "mode": mode,
            "i": point["i"],
            "k": point["k"],
            "r": point["r"]
        })

    return resolved


def generate_g71(
    start_x,
    start_z,
    profile,
    depth,
    retract,
    finish_x=0.0,
    finish_z=0.0,
    feed=0.25,
    diameter_mode=True
):
    """
    Simplified G71 roughing-cycle path generator.

    Supports longitudinal roughing of monotonic OD profiles.
    It is not a complete replacement for the controller's
    FANUC Type I / Type II cycle implementation.
    """

    result = CycleResult()

    if not profile:
        result.errors.append("G71 profile is empty")
        return result

    if depth <= 0:
        result.errors.append("G71 depth must be positive")
        return result

    resolved = resolve_profile(profile, start_x, start_z)

    target_x = min(p["x"] for p in resolved)

    if target_x >= start_x:
        result.warnings.append(
            "Profile does not reduce diameter from the starting stock"
        )

    current_x = start_x
    step = depth * (2 if diameter_mode else 1)

    if step <= 0:
        result.errors.append("Invalid roughing step")
        return result

    while current_x - step > target_x:

        current_x -= step

        # Position at the next roughing depth.
        result.motions.append(
            Motion(
                current_x,
                start_z,
                "G00",
                feed,
                "G71 roughing approach",
                False,
                "G71"
            )
        )

        # Follow the axial roughing path.
        for point in resolved:

            z = point["z"]

            result.motions.append(
                Motion(
                    current_x,
                    z,
                    "G01",
                    feed,
                    "G71 longitudinal roughing",
                    True,
                    "G71"
                )
            )

        # Retract before the next pass.
        result.motions.append(
            Motion(
                current_x + retract * 2,
                resolved[-1]["z"],
                "G00",
                feed,
                "G71 retract",
                False,
                "G71"
            )
        )

    # Final approach near the finishing allowance.
    result.motions.append(
        Motion(
            target_x + finish_x,
            start_z,
            "G00",
            feed,
            "G71 final roughing approach",
            False,
            "G71"
        )
    )

    for point in resolved:

        result.motions.append(
            Motion(
                point["x"] + finish_x,
                point["z"] + finish_z,
                "G01",
                feed,
                "G71 final roughing",
                True,
                "G71"
            )
        )

    result.warnings.append(
        "G71 path generation is simplified; validate profile geometry, "
        "retract behaviour and Type I/II selection before machine use."
    )

    return result


def generate_g70(profile, feed=0.15):

    result = CycleResult()

    if not profile:
        result.errors.append("G70 profile is empty")
        return result

    for point in profile:

        if point["mode"] == "G00":
            cutting = False
        else:
            cutting = True

        result.motions.append(
            Motion(
                point["x"],
                point["z"],
                point["mode"] or "G01",
                feed,
                "G70 finishing",
                cutting,
                "G70"
            )
        )

    return result


def generate_g94(
    current_x,
    current_z,
    target_x,
    target_z,
    retract,
    feed
):
    """Simplified single-pass facing cycle."""

    result = CycleResult()

    result.motions.append(
        Motion(
            current_x,
            current_z,
            "G00",
            feed,
            "G94 facing approach",
            False,
            "G94"
        )
    )

    result.motions.append(
        Motion(
            target_x,
            target_z,
            "G01",
            feed,
            "G94 facing cut",
            True,
            "G94"
        )
    )

    result.motions.append(
        Motion(
            target_x,
            target_z + retract,
            "G00",
            feed,
            "G94 retract",
            False,
            "G94"
        )
    )

    return result


def generate_g92(
    current_x,
    current_z,
    target_x,
    target_z,
    pitch,
    passes=1
):
    """
    Simplified G92 threading visualization.

    Actual threading requires spindle synchronization,
    thread geometry, infeed strategy and controller settings.
    """

    result = CycleResult()

    if pitch <= 0:
        result.errors.append("Thread pitch must be positive")
        return result

    if passes < 1:
        result.errors.append("Invalid threading pass count")
        return result

    for index in range(passes):

        result.motions.append(
            Motion(
                current_x - index * 0.1,
                current_z,
                "G00",
                0,
                "G92 threading approach",
                False,
                "G92"
            )
        )

        result.motions.append(
            Motion(
                target_x,
                target_z,
                "G32",
                pitch,
                "G92 threading pass",
                True,
                "G92"
            )
        )

    result.warnings.append(
        "Visual threading approximation only; no spindle-phase "
        "synchronization is implemented."
    )

    return result


def generate_g76(
    current_x,
    current_z,
    target_x,
    target_z,
    pitch,
    passes=5
):
    """Simplified threading-cycle visualization."""

    return generate_g92(
        current_x,
        current_z,
        target_x,
        target_z,
        pitch,
        passes
    )


def generate_g75(
    current_x,
    current_z,
    target_x,
    target_z,
    depth,
    retract,
    feed
):
    """Simplified OD/ID grooving path."""

    result = CycleResult()

    if depth <= 0:
        result.errors.append("Grooving depth must be positive")
        return result

    x = current_x

    while abs(target_x - x) > 1e-6:

        direction = 1 if target_x > x else -1

        x += direction * min(
            depth,
            abs(target_x - x)
        )

        result.motions.append(
            Motion(
                x,
                current_z,
                "G01",
                feed,
                "G75 grooving cut",
                True,
                "G75"
            )
        )

        result.motions.append(
            Motion(
                x + direction * retract,
                current_z,
                "G00",
                feed,
                "G75 retract",
                False,
                "G75"
            )
        )

    return result

