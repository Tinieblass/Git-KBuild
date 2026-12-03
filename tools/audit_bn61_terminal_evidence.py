#!/usr/bin/env python3
"""Replay the BN61 telemetry and check terminal-voltage evidence offline."""

import argparse
import hashlib
import json
from pathlib import Path

from bn61_offline_pilot import evaluate_case, evaluate_plan


def read_pinned(path, expected_hash):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_hash:
        raise ValueError(f"SHA-256 mismatch: {path.name}")
    return raw


def classify_terminal(point):
    if any(point.get(field) is not True for field in (
        "exact_pack_matched", "pack_limit_authenticated", "calibrated_terminal_reading",
    )):
        return {"status": "BLOCKED_TERMINAL_EVIDENCE"}

    voltage = point.get("voltage_uV")
    uncertainty = point.get("expanded_uncertainty_uV")
    limit = point.get("applicable_limit_uV")
    if any(type(value) is not int or value <= 0 for value in (voltage, uncertainty, limit)):
        return {"status": "INVALID_TERMINAL_EVIDENCE"}
    if uncertainty >= voltage:
        return {"status": "INVALID_TERMINAL_EVIDENCE"}

    lower = voltage - uncertainty
    upper = voltage + uncertainty
    if lower > limit:
        status = "ABOVE_LIMIT_AT_RECORDED_POINT"
    elif upper > limit:
        status = "INCONCLUSIVE_UNCERTAINTY_OVERLAPS_LIMIT"
    else:
        status = "AT_OR_BELOW_LIMIT_AT_RECORDED_POINT"
    return {"status": status, "lower_uV": lower, "upper_uV": upper, "limit_uV": limit}


def audit(matrix, evidence, photo_verified):
    replay = evaluate_plan(matrix)
    label = evidence["purchased_model_label"]
    voltage_case = next(case for case in matrix["test_cases"] if case["id"] == "C05_HIGH_REPORTED_VBAT")
    recorded = {**voltage_case["input"], "limit_uv": label["printed_charge_limit_uV"]}
    telemetry = evaluate_case({**voltage_case, "input": recorded})
    word23 = next(case for case in replay["cases"] if case["id"] == "C08_WORD23_REFERENCE_MATH")
    controls = []
    for case in evidence["terminal_controls"]:
        actual = classify_terminal(case["input"])
        controls.append({
            "id": case["id"], "expected": case["expected"],
            "matches": actual["status"] == case["expected"], **actual,
        })
    return {
        "original_cases_passed": replay["cases_passed"],
        "original_case_count": replay["case_count"],
        "all_expected_outcomes_matched": (
            replay["offline_case_matrix"] == "PASS"
            and bool(controls) and all(control["matches"] for control in controls)
        ),
        "label": {**label, "local_image_sha256_verified": photo_verified},
        "historical_telemetry": {
            "reported_voltage_uV": recorded["reported_uv"],
            "printed_limit_uV": recorded["limit_uv"],
            "module_state_at_capture": "UNKNOWN",
            "usable_as_clean_baseline": False,
            **telemetry,
        },
        "reference_word23_result": word23["details"],
        "terminal_controls_synthetic": controls,
        "real_terminal_measurement": "PENDING",
        "charge_decision": replay["decision"],
        "device_access": False,
        "charging_test_authorized": False,
        "flashable_output_created": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--label-image", type=Path)
    args = parser.parse_args()
    evidence = json.loads(args.evidence.read_bytes())
    original = evidence["original_fixture"]
    matrix_path = args.evidence.parent / original["filename"]
    matrix = json.loads(read_pinned(matrix_path, original["sha256"]))
    photo_verified = None
    if args.label_image is not None:
        read_pinned(args.label_image, evidence["purchased_model_label"]["image_sha256"])
        photo_verified = True
    result = audit(matrix, evidence, photo_verified)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["all_expected_outcomes_matched"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
