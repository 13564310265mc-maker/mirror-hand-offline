"""Generate artificial linear trajectories with two injected switch offsets."""
import csv
from pathlib import Path
from compare import COLUMNS, POINTS


def generate(path, offset):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        for i in range(8):
            shift = offset if i in (2, 5) else 0
            points = [c for p in range(len(POINTS))
                      for c in (80 + p*3 + i + shift, 120 + p + i*2)]
            writer.writerow([i/25, int(i in (2, 5)), int(i != 6)] +
                            (points if i != 6 else [""]*len(points)))


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent / "examples"
    folder.mkdir(exist_ok=True)
    generate(folder / "baseline.csv", 6)
    generate(folder / "candidate.csv", 2)
