import json
from pathlib import Path


RESULTS_DIR = Path("results")
OUTPUT_FILE = RESULTS_DIR / "final_benchmark.json"


FILES = [
    "point_lookup.json",
    "traversal_1hop.json",
    "traversal_2hop.json",
    "traversal_3hop.json",
    "aggregation.json",
    "concurrency.json",
]


def load_json(filename):
    path = RESULTS_DIR / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Missing result file: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def main():

    consolidated = {}

    for filename in FILES:

        print(f"Loading {filename}...")

        data = load_json(filename)

        key = Path(filename).stem

        consolidated[key] = data

    output = {
        "dataset": {
            "nodes": 7115,
            "relationships": 103689,
            "benchmark_ids": 100
        },
        "results": consolidated
    }

    OUTPUT_FILE.write_text(
        json.dumps(
            output,
            indent=2
        ),
        encoding="utf-8"
    )

    print()
    print("=" * 50)
    print("Benchmark consolidation complete.")
    print("=" * 50)

    print(
        f"Results saved to: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()