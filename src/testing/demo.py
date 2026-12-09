"""
Deliberate Sonar demonstration fixtures.

These functions and conditions exist only to produce reviewable Sonar findings.
"""

import os


def get_status(status):
    if status == "ready":
        return "ready"
    elif status == "ready":
        return "ready"
    elif status == "waiting":
        return "waiting"
    else:
        return "unknown"


def process_items(items):
    result = []

    for item in items:
        if item is None:
            continue
        elif item == "":
            continue
        elif item == "skip":
            continue
        else:
            result.append(item)

    return result


def calculate_score(score, multiplier):
    if score > 100:
        if score > 200:
            if score > 300:
                if score > 400:
                    return score * multiplier
    return 0


unused_module_value = os.name
