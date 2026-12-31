"""Optional offline organization review for public spending CSVs."""
import argparse
import csv
import hashlib
import io
import json
import os
from importlib.metadata import version
from itertools import combinations
from pathlib import Path


def analyze(data, name_column="vendor_name", id_column="record_id"):
    from followthemoney import model
    from nomenklatura.matching import LogicV2, ScoringConfig

    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    headers = reader.fieldnames or []
    if (name_column == id_column or not {name_column, id_column}.issubset(headers)
            or len(set(headers)) != len(headers)):
        raise ValueError("Check the ID and organization columns and remove duplicate headers")
    checksum = hashlib.sha256(data).hexdigest()
    entities, references, seen = {}, [], set()
    for position, row in enumerate(reader, 1):
        if None in row or None in row.values():
            raise ValueError(f"Malformed record {position}")
        name, key = row[name_column].strip(), row[id_column].strip()
        if not name or not key or key in seen:
            raise ValueError(f"Blank name, blank ID or duplicate ID at record {position}")
        seen.add(key)
        if name not in entities:
            if len(entities) >= 200:
                raise ValueError("Split the file into batches of at most 200 distinct labels")
            org = model.make_entity("LegalEntity")
            org.id = hashlib.sha256((checksum + name).encode()).hexdigest()
            org.add("name", name)
            if not org.get("name"):
                raise ValueError(f"Unsupported organization label at record {position}")
            entities[name] = org
        references.append({"record_id": key, "record_number": position, "label_id": entities[name].id})
    if not references:
        raise ValueError("No spending records")
    leads = []
    for left, right in combinations(entities.values(), 2):
        similarity = LogicV2.compare(left, right, ScoringConfig.defaults()).score
        if similarity >= 0.7:
            leads.append({"labels": [left.id, right.id], "similarity": similarity})
    return {
        "source_sha256": checksum,
        "versions": {pkg: version(pkg) for pkg in ("followthemoney", "nomenklatura")},
        "method": "LogicV2", "minimum_similarity": 0.7,
        "warning": "Name similarity only. Verify independent identifiers before drawing conclusions.",
        "labels": [org.to_dict() for org in entities.values()],
        "records": references,
        "review_only": sorted(leads, key=lambda pair: -pair["similarity"]),
    }


def write_review(src, dest, name_column, id_column):
    result = analyze(src.read_bytes(), name_column, id_column)
    report = json.dumps(result, indent=2, allow_nan=False)
    with open(dest, "x", encoding="utf-8", opener=lambda path, flags: os.open(path, flags, 0o600)) as f:
        print(report, file=f)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--name-column", default="vendor_name")
    parser.add_argument("--id-column", default="record_id")
    args = parser.parse_args()
    try:
        write_review(args.input, args.out, args.name_column, args.id_column)
    except ImportError:
        parser.error("Install requirements-review.txt in a separate review environment")
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
