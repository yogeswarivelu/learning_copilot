# memory/mastery_tracker.py

import json
import os

MASTERY_FILE = "memory/mastery.json"


def load_mastery():
    if not os.path.exists(MASTERY_FILE):
        return {}

    with open(MASTERY_FILE, "r") as f:
        return json.load(f)


def save_mastery(data):
    with open(MASTERY_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_mastery(topic):
    data = load_mastery()
    if topic not in data:
        return 0  # default mastery
    return data[topic]["mastery"]


def update_mastery(topic, score):
    data = load_mastery()

    if topic not in data:
        data[topic] = {
            "attempts": 1,
            "avg_score": score,
            "mastery": score
        }
    else:
        prev_attempts = data[topic]["attempts"]
        prev_avg = data[topic]["avg_score"]

        new_attempts = prev_attempts + 1
        new_avg = (prev_avg * prev_attempts + score) / new_attempts

        data[topic]["attempts"] = new_attempts
        data[topic]["avg_score"] = round(new_avg, 2)
        data[topic]["mastery"] = round(new_avg, 2)

    save_mastery(data)
