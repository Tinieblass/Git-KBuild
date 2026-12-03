#!/usr/bin/env python3
"""Compare existing Gen4 source pairs and print byte and metadata differences."""
import argparse
import hashlib
import json
import re
from itertools import groupby
from pathlib import Path

from bn61_profile_rosetta import strip_comments
from gen4_profile_inspect import PROFILE_BYTES, inspect, load_profile

PROFILE_START_WORD = 65
KNOWN_BYTES = {
    26: "Rslow coefficient", 27: "Rslow coefficient",
    28: "Rslow coefficient", 29: "Rslow coefficient",
    352: "Rslow control (bit 1 only)",
    412: "internal capacity", 413: "internal capacity",
}


def read_source(folder, entry):
    filename = folder / entry["file"]
    raw = filename.read_bytes()
    git_blob = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if git_blob != entry["git_blob"]:
        raise ValueError(f"{filename.name}: source does not match pinned git blob")
    profile = load_profile(filename)
    if len(profile["payload"]) != PROFILE_BYTES + 2:
        raise ValueError(f"{filename.name}: expected a Linux DTSI profile")
    fields = {}
    clean = strip_comments(raw.decode("utf-8-sig"))
    properties = re.finditer(r"([\w-]+,[\w-]+)\s*=\s*(.*?);", clean, flags=re.S)
    for prop in properties:
        name, value = prop.groups()
        if name != "qcom,fg-profile-data":
            fields[name] = " ".join(value.split())
    return profile, fields


def inclusive_runs(offsets):
    runs = []
    for _, group in groupby(enumerate(offsets), key=lambda item: item[1] - item[0]):
        run = [value for _, value in group]
        runs.append([run[0], run[-1]])
    return runs


def compare(before, after):
    old, old_fields = before
    new, new_fields = after
    changed = [
        index for index, (left, right) in enumerate(zip(old["payload"], new["payload"]))
        if left != right
    ]
    unknown = [offset for offset in changed if offset < PROFILE_BYTES and offset not in KNOWN_BYTES]
    return {
        "different_bytes": len(changed),
        "different_byte_ranges_inclusive": inclusive_runs(changed),
        "different_sram_word_ranges_inclusive": inclusive_runs(sorted({
            PROFILE_START_WORD + offset // 2 for offset in changed if offset < PROFILE_BYTES
        })),
        "changed_bytes_without_a_mapped_field": len(unknown),
        "mapped_byte_changes": {
            str(offset): KNOWN_BYTES[offset] for offset in changed if offset in KNOWN_BYTES
        },
        "rslow_shape_bit_changed": bool((old["payload"][352] ^ new["payload"][352]) & 2),
        "modified_metadata": {
            key: {"before": old_fields.get(key), "after": new_fields.get(key)}
            for key in sorted(old_fields.keys() | new_fields.keys())
            if old_fields.get(key) != new_fields.get(key)
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("sources", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        documents = {
            key: read_source(args.sources, entry) for key, entry in manifest["sources"].items()
        }
        sources = {}
        for key, entry in manifest["sources"].items():
            metadata = inspect(documents[key][0])
            sources[key] = {
                **{field: entry[field] for field in ("file", "url", "git_blob")},
                "source_sha256": metadata["source"]["source_sha256"],
                "payload_sha256": metadata["payload_sha256"],
                "checksum": metadata["checksum"],
                "internal_nominal_mAh": metadata["decoded_fields"]["nominal_capacity"]["value_mAh"],
            }
        pairs = []
        for pair in manifest["pairs"]:
            descriptor = {
                field: pair[field]
                for field in ("before", "after", "change_url", "kind", "isolates_known_ocv_input")
                if field in pair
            }
            pairs.append({
                **descriptor,
                **compare(documents[pair["before"]], documents[pair["after"]]),
            })
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps({
        "schema": "gen4-source-pair-diff-v1",
        "sources": sources,
        "pairs": pairs,
        "gen4_profile_emitted": False,
        "safe_to_flash": False,
    }, indent=2))


if __name__ == "__main__":
    main()
