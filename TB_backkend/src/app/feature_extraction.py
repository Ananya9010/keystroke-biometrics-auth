import numpy as np


def extract_features(events):

    hold_times = []
    flight_times = []

    key_down_times = {}

    previous_key_up = None

    backspace_count = 0
    shift_count = 0

    for event in events:

        key = event["key"]
        event_type = event["type"]
        time = event["time"]

        if key == "Backspace":
            backspace_count += 1

        if key == "Shift":
            shift_count += 1

        if event_type == "down":

            key_down_times[key] = time

            if previous_key_up is not None:
                flight_times.append(
                    time - previous_key_up
                )

        elif event_type == "up":

            if key in key_down_times:

                hold_time = (
                    time -
                    key_down_times[key]
                )

                hold_times.append(
                    hold_time
                )

            previous_key_up = time

    if len(hold_times) == 0:
        hold_times = [0]

    if len(flight_times) == 0:
        flight_times = [0]

    total_keys = len(hold_times)

    total_time = (
        max(
            [e["time"] for e in events]
        )
        -
        min(
            [e["time"] for e in events]
        )
    ) / 1000

    typing_speed = (
        total_keys / total_time
        if total_time > 0
        else 0
    )

    features = [

        np.mean(hold_times),
        np.std(hold_times),
        np.min(hold_times),
        np.max(hold_times),
        np.median(hold_times),

        np.mean(flight_times),
        np.std(flight_times),
        np.min(flight_times),
        np.max(flight_times),
        np.median(flight_times),

        total_keys,
        total_time,
        typing_speed,

        backspace_count,
        shift_count

    ]

    return features

