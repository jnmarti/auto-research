"""Emit the session dispatch messages without launching or spending credits."""

import json

models = {
    "a": "gpt-5.6-luna",
    "d": "gpt-6-luna",
    "b": "gpt-6.1-sol",
    "c": "gpt-6.3-astra",
    "x": "gpt-5.6-sol",
    "p": None,
}


def task(key):
    data = dict(
        task_name="s"
        + key
        + ("r" if key in {"c3", "c4", "a4", "b4", "d4", "p4"} else ""),
        fork_turns="none",
        message=f"You are a questionnaire participant. Your ID is {key}. Read /workspace/instructions.txt and follow it through all sheets.",
    )
    if models[key[0]]:
        data["model"] = models[key[0]]
    return data


if __name__ == "__main__":
    for i in range(1, 7):
        for g in models:
            print(json.dumps(task(g + str(i))))
