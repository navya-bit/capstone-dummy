"""
split_metadata.py

Splits metadata files into train/ and eval/ folders based on data_split.json.

Usage:
    python split_metadata.py \
        --split data_split.json \
        --source /path/to/metadata/files \
        --output /path/to/output/dir

The script will create:
    <output>/train/<file>.json
    <output>/eval/<file>.json
"""

import json
import shutil
import argparse
from pathlib import Path


def split_metadata(split_json: str, source_dir: str, output_dir: str, copy: bool = True):
    split_path = Path(split_json)
    source = Path(source_dir)
    output = Path(output_dir)

    # Load split config
    with open(split_path) as f:
        splits = json.load(f)

    missing = []
    moved = {"train": 0, "eval": 0}

    for split_name, filenames in splits.items():
        dest_dir = output / split_name
        dest_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n[{split_name}] → {dest_dir}  ({len(filenames)} files)")

        for filename in filenames:
            src_file = source / filename
            dst_file = dest_dir / filename

            if not src_file.exists():
                missing.append(str(src_file))
                continue

            if copy:
                shutil.copy2(src_file, dst_file)
            else:
                shutil.move(str(src_file), dst_file)

            moved[split_name] += 1

    # Summary
    print("\n── Summary ──────────────────────────")
    for split_name, count in moved.items():
        print(f"  {split_name:10s}: {count} files")
    if missing:
        print(f"\n  ⚠ {len(missing)} file(s) not found in source:")
        for m in missing[:10]:
            print(f"    {m}")
        if len(missing) > 10:
            print(f"    ... and {len(missing) - 10} more")
    else:
        print("  ✓ All files found and copied.")
    print("─────────────────────────────────────")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Split metadata files into train/eval folders.")
    parser.add_argument("--split",  required=True, help="Path to data_split.json")
    parser.add_argument("--source", required=True, help="Directory containing the metadata files")
    parser.add_argument("--output", required=True, help="Output directory (train/ and eval/ created here)")
    parser.add_argument("--move",   action="store_true", help="Move files instead of copying (default: copy)")
    args = parser.parse_args()

    split_metadata(
        split_json=args.split,
        source_dir=args.source,
        output_dir=args.output,
        copy=not args.move,
    )