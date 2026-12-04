#!/usr/bin/env python3
"""Compare the unconditional power-supply enum and sysfs array by ordinal."""

import argparse
import hashlib
import json
from pathlib import Path
import re


EXPECTED = (
    "status", "online", "voltage_now", "constant_charge_voltage",
    "fastcharge_mode", "vbatt_full_vol", "fcc_vbatt_full_vol",
)
COMMENT = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)
PROP = re.compile(r"(POWER_SUPPLY_PROP_[A-Z0-9_]+)(?:\s*=\s*(0))?")
ATTR = re.compile(r"POWER_SUPPLY_ATTR\(([a-z0-9_]+)\)")


def load_source(path):
    raw = path.read_bytes()
    blob = b"blob " + str(len(raw)).encode() + b"\0" + raw
    return COMMENT.sub("", raw.decode("utf-8")), {
        "filename": path.name,
        "git_blob": hashlib.sha1(blob).hexdigest(),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def unconditional_prefix(text, declaration):
    match = re.search(declaration, text)
    if match is None:
        raise ValueError("declaration not found")
    prefix = re.split(r"^\s*#|^\s*};", text[match.end():], maxsplit=1, flags=re.M)[0]
    items = [item.strip() for item in prefix.split(",")]
    if items.pop():
        raise ValueError("unconditional prefix does not end at a complete entry")
    return items


def audit(header_path, sysfs_path):
    header, header_id = load_source(header_path)
    sysfs, sysfs_id = load_source(sysfs_path)
    if re.search(r"psp\s*=\s*attr\s*-\s*power_supply_attrs\s*;", sysfs) is None:
        raise ValueError("sysfs implementation does not use this ordinal rule")
    props = [PROP.fullmatch(item) for item in unconditional_prefix(
        header, r"enum\s+power_supply_property\s*\{",
    )]
    attrs = [ATTR.fullmatch(item) for item in unconditional_prefix(
        sysfs, r"struct\s+device_attribute\s+power_supply_attrs\[\]\s*=\s*\{",
    )]
    if not props or any(not item for item in [*props, *attrs]):
        raise ValueError("unsupported initializer in unconditional prefix")
    if any(item.group(2) is not None for item in props[1:]):
        raise ValueError("unsupported explicit enum assignment")
    if len(props) != len(attrs):
        raise ValueError("enum and sysfs prefixes end at different indices")

    entries = {
        attr.group(1): {"index": index, "property": prop.group(1)}
        for index, (attr, prop) in enumerate(zip(attrs, props))
    }
    if len(entries) != len(attrs) or any(name not in entries for name in EXPECTED):
        raise ValueError("ambiguous array or missing battery attributes")
    return {
        "enum_header": header_id,
        "sysfs_source": sysfs_id,
        "unconditional_slots_checked": len(entries),
        "mapping": {name: entries[name] for name in EXPECTED},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("header", type=Path)
    parser.add_argument("sysfs", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.header, args.sysfs), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
