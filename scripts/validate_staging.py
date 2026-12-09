"""Validate the staging schema and check every exported row against reconciliation."""

import argparse
import json
from pathlib import Path

from scripts.collect_bebop import ACTIVE_LEVELS, ROOT
from scripts.package_audit import validate_projected_rows


def validate(directory: Path) -> int:
    from jsonschema import Draft202012Validator, FormatChecker

    schema = json.loads((ROOT / "schemas" / "staging-row.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    summary = json.loads((directory / "summary.json").read_bytes())
    reconciliation = json.loads((directory / "row-reconciliation.json").read_bytes())
    reconciled_ids = {row["row_id"] for row in reconciliation}
    if len(reconciliation) != len(reconciled_ids) or len(reconciliation) != summary["rows_reconciled"]:
        raise ValueError("Row reconciliation is incomplete or has duplicate source locators")
    shareable = summary["shareable_projection"]
    expected = {row["row_id"] for row in reconciliation
                if (row["disposition"] == "staged" if shareable else row["level"] in ACTIVE_LEVELS)}
    ids = set()
    for level in ACTIVE_LEVELS:
        rows = json.loads((directory / "staging" / f"{level.lower()}.json").read_bytes())
        for row in rows:
            if row["row_id"] in ids or row["level"] != level:
                raise ValueError(f"Unexpected staging identity or level: {row['row_id']}")
            validator.validate(row)
            ids.add(row["row_id"])
    if ids != expected:
        raise ValueError("Staging identities differ from the reconciliation report")
    if shareable:
        validate_projected_rows(directory, summary)
    return len(ids)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        print(f"Validated {validate(args.directory)} staged rows")
    except ImportError:
        parser.exit(1, "Install the JSON Schema verifier from REPRODUCING.md\n")


if __name__ == "__main__":
    main()
