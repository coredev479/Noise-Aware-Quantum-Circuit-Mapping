#!/usr/bin/env python3
"""Merge the split development or held-out CSV files into one dataset.

Each part contains a header row. The merged output writes the header once,
then appends data rows from each part in lexical part-number order.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


CONFIG = {
    "development": (
        Path("data/development/parts"),
        Path("data/development/17_cv_sweep_raw_combined.csv"),
    ),
    "heldout": (
        Path("data/heldout/parts"),
        Path("data/heldout/19_heldout_cv_raw_combined.csv"),
    ),
}


def merge_parts(dataset: str) -> tuple[Path, int]:
    input_dir, output_path = CONFIG[dataset]
    parts = sorted(input_dir.glob("part_*.csv"))

    if not parts:
        raise FileNotFoundError(f"No part_*.csv files found in {input_dir}")

    header: list[str] | None = None
    rows_written = 0
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as output_file:
        writer = None

        for part in parts:
            with part.open("r", newline="", encoding="utf-8") as input_file:
                reader = csv.reader(input_file)
                part_header = next(reader, None)

                if not part_header:
                    raise ValueError(f"Missing header in {part}")

                if header is None:
                    header = part_header
                    writer = csv.writer(output_file)
                    writer.writerow(header)
                elif part_header != header:
                    raise ValueError(
                        f"Header mismatch in {part}; refusing to merge."
                    )

                assert writer is not None
                for row in reader:
                    if row:
                        writer.writerow(row)
                        rows_written += 1

    return output_path, rows_written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dataset",
        choices=sorted(CONFIG),
        required=True,
        help="Which dataset to reconstruct.",
    )
    args = parser.parse_args()

    output_path, row_count = merge_parts(args.dataset)
    print(f"Wrote {row_count:,} data rows to {output_path}")


if __name__ == "__main__":
    main()
