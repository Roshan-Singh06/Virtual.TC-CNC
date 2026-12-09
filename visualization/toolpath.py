
import math


def motion_to_dict(motion):

    return {

        "x": motion.x,

        "z": motion.z,

        "mode": motion.mode,

        "feed": motion.feed,

        "cutting": motion.cutting,

        "description": motion.description,

        "cycle": motion.cycle

    }


def generate_toolpath(motions):

    return [
        motion_to_dict(motion)
        for motion in motions
    ]


def interpolate_motion(
    start,
    end,
    steps=20
):

    steps = max(2, int(steps))

    points = []

    for i in range(steps + 1):

        t = i / steps

        x = start["x"] + (
            end["x"] - start["x"]
        ) * t

        z = start["z"] + (
            end["z"] - start["z"]
        ) * t

        points.append({

            "x": x,

            "z": z,

            "cutting": end.get(
                "cutting", False
            )

        })

    return points


def calculate_animation_frames(
    motions,
    resolution=20
):

    if not motions:
        return []

    frames = []

    previous = {

        "x": motions[0].x,

        "z": motions[0].z

    }

    for motion in motions:

        current = {

            "x": motion.x,

            "z": motion.z

        }

        segment = interpolate_motion(
            previous,
            current,
            resolution
        )

        for point in segment:

            point["mode"] = motion.mode

            point["cycle"] = motion.cycle

            point["cutting"] = motion.cutting

            frames.append(point)

        previous = current

    return frames


def get_toolpath_distance(motions):

    distance = 0.0

    previous = None

    for motion in motions:

        current = (motion.x, motion.z)

        if previous is not None:

            distance += math.sqrt(

                (current[0] - previous[0]) ** 2 +

                (current[1] - previous[1]) ** 2

            )

        previous = current

    return distance

