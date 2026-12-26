"""Compare stereo hand landmark jitter at shared tracking switches."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import quantiles

POINTS = tuple(f"{view}{i}" for view in "LR" for i in range(21))
COLUMNS = ["t_s", "switch", "tracked"] + [
    f"{point}_{axis}" for point in POINTS for axis in "uv"
]


def read(path):
    frames = []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if len(set(fields)) != len(fields) or not set(COLUMNS).issubset(fields):
            raise ValueError(f"{path}: missing or duplicate columns")
        for row in reader:
            try:
                time = float(row["t_s"])
                if not math.isfinite(time) or (frames and time <= frames[-1][0]):
                    raise ValueError("timestamps must be finite and increasing")
                if any(row[k] not in ("0", "1") for k in ("tracked", "switch")):
                    raise ValueError("expected binary flags")
                coords = None
                if row["tracked"] == "1":
                    coords = tuple(float(row[k]) for k in COLUMNS[3:])
                    if not all(map(math.isfinite, coords)):
                        raise ValueError("nonfinite coordinate")
                frames.append((time, row["switch"] == "1", coords))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"{path} line {reader.line_num}: {exc}") from exc
    if not frames:
        raise ValueError(f"{path}: empty recording")
    return frames


def errors(frames, index):
    before, current, after = frames[index-1:index+2]
    delta = [b - (a + c) / 2 for a, b, c in zip(before[2], current[2], after[2])]
    return [math.hypot(x, y) for x, y in zip(delta[::2], delta[1::2])]


def compare(old, new):
    if [r[0] for r in old] != [r[0] for r in new]:
        raise ValueError("recordings must have identical timestamps")
    shared = [i for i, (a, b) in enumerate(zip(old, new)) if a[1] and b[1]]
    valid = [i for i in shared if 0 < i < len(old)-1 and all(
        frame[2] is not None for run in (old, new) for frame in run[i-1:i+2]
    )]

    def score(run):
        if not valid:
            return None
        values = [v for i in valid for v in errors(run, i)]
        return quantiles(values, n=100, method="inclusive")[94]

    return dict(shared=len(shared), evaluated=len(valid), excluded=len(shared)-len(valid),
                baseline_p95_px=score(old), candidate_p95_px=score(new))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    args = parser.parse_args()
    try:
        print(json.dumps(compare(read(args.baseline), read(args.candidate)), allow_nan=False))
    except (ValueError, OSError, csv.Error) as problem:
        parser.error(str(problem))
