#!/usr/bin/python3
"""Script that generates 10-fold train/test splits"""

import sys
import random
from pathlib import Path

FOLD_DIRNAME = "X-fold-sets"
SPLIT_RATIO = 0.5  # 0.7 indicates 70% train and 30% test
FOLDS = 10

POS_TRAIN_FILE = "train.f"
NEG_TRAIN_FILE = "train.n"
POS_TEST_FILE = "test.f"
NEG_TEST_FILE = "test.n"


def set_dir(dirname: str = FOLD_DIRNAME) -> Path:
    """set path for train-test sets"""
    current_path = Path.cwd()
    target_path = current_path / dirname

    if target_path.exists():
        print(
            f"Directory '{target_path.resolve()}' already exists. New sets will override existing sets.\nDo you wish to continue?(y/N)"
        )
        x = input()
        if x not in ["y", "N"]:
            print("Invalid input. Exiting.")
            sys.exit(1)
        elif x == "N":
            print("Exiting.")
            sys.exit(0)
    else:
        target_path.mkdir(parents=True, exist_ok=True)

    return target_path


def validate_files(og_files: dict[str, Path]) -> None:
    """Utility fucntion to validate if files exists"""
    for _, filepath in og_files.items():
        if not filepath.exists():
            raise FileNotFoundError(f"File '{filepath.resolve()}' does not exist.")


def generate_sets(
    target_path: Path, folds: int = FOLDS, split: float = SPLIT_RATIO
) -> None:
    """Generate Data splits in files"""

    # Get OG files
    current_path = Path.cwd()
    pos_train = current_path / POS_TRAIN_FILE
    neg_train = current_path / NEG_TRAIN_FILE
    pos_test = current_path / POS_TEST_FILE
    neg_test = current_path / NEG_TEST_FILE

    og_files = {
        "pos_train": pos_train,
        "neg_train": neg_train,
        "pos_test": pos_test,
        "neg_test": neg_test,
    }

    validate_files(og_files)

    random.seed(42)
    pos_lines = pos_train.read_text().splitlines() + pos_test.read_text().splitlines()
    neg_lines = neg_train.read_text().splitlines() + neg_test.read_text().splitlines()

    for i in range(folds):
        random.shuffle(pos_lines)
        random.shuffle(neg_lines)

        pos_train_lines = pos_lines[: int(len(pos_lines) * split)]
        pos_test_lines = pos_lines[int(len(pos_lines) * split) :]

        neg_train_lines = neg_lines[: int(len(neg_lines) * split)]
        neg_test_lines = neg_lines[int(len(neg_lines) * split) :]

        # Write to files in path
        pos_train_out = target_path / f"train_{i + 1}.f"
        pos_test_out = target_path / f"test_{i + 1}.f"
        neg_train_out = target_path / f"train_{i + 1}.n"
        neg_test_out = target_path / f"test_{i + 1}.n"

        pos_train_out.write_text("\n".join(pos_train_lines) + "\n")
        pos_test_out.write_text("\n".join(pos_test_lines) + "\n")
        neg_train_out.write_text("\n".join(neg_train_lines) + "\n")
        neg_test_out.write_text("\n".join(neg_test_lines) + "\n")

        print(
            f"Generated split {i + 1}: {len(pos_train_lines)} pos_train {len(pos_test_lines)} pos_test, {len(neg_train_lines)} neg_train {len(neg_test_lines)} neg_test"
        )


def main():
    # Create path to store datasets
    dataset_path = set_dir()
    generate_sets(dataset_path, folds=FOLDS, split=SPLIT_RATIO)


if __name__ == "__main__":
    main()
