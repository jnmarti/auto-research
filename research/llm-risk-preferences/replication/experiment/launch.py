"""Print reconstructed Codex task arguments. Does not start new agents."""

import json
from pathlib import Path

# Labels as passed, not an assertion about the services' underlying checkpoints.
models = {
    "reference": None,
    "a": "gpt-5.6-luna",
    "b": "gpt-6.1-sol",
    "c": "gpt-6.3-astra",
    "x": "gpt-5.6-sol",
    "d": "gpt-6-luna",
}
inline = """You are participant {i} in a questionnaire. In /workspace/pilot read only forms/start.txt. Write answers/{i}.txt with the two numerical answers on one line separated by space, then practice rows T1 and T2 each on its own line as label, space, 20 A/B letters. Run python check.py {i} to receive your questionnaire (allow 9000 output tokens). Append your own choices to that file, each sheet on a new line (two digit number, space, 20 A/B letters). Run python check.py {i} to verify format. Make all decisions yourself without calculation tools, scripts to decide choices, external information or contact with others. Tools are for file I/O and format only. Do not read any other files. Return only completion status."""


def task(g, i):
    root = "/workspace/luna" if g == "d" else "/workspace/comparison"
    msg = f"You are participant N={i} in a questionnaire. Assigned working directory {root}/{g}. Read {root}/instructions.txt and follow it."
    name = f"{g}{i}"
    if g == "reference":
        name = "one two three four five six".split()[i - 1]
        msg = inline.format(i=i)
    elif g == "d" or name == "a6":
        msg += f" Use answers/{i}.txt and python check.py {i}."
    elif name in ["b1", "c1"]:
        pass
    elif name in ["x1", "x2", "b3", "c3"]:
        msg += f" Replace N with {i}."
    else:
        msg += f" Replace N with {i} in filenames and commands."
    if name in ["a1", "a2", "b2", "c2"]:
        name += "r"
    result = {"task_name": name, "fork_turns": "none", "message": msg}
    if models[g]:
        result["model"] = models[g]
    return result


if __name__ == "__main__":
    for g in models:
        for i in range(1, 7):
            print(json.dumps(task(g, i)))
