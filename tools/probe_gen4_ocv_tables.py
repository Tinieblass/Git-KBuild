#!/usr/bin/env python3
"""Compare bounded Gen4 table and delta hypotheses with two QG reference pairs."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from bn61_profile_rosetta import parse_qg_luts, strip_comments
from gen4_profile_inspect import PROFILE_BYTES, load_profile

POINT_COUNTS = (8, 11, 16, 21, 32, 51)
WORD_SCALES_MV = (0.1, 0.244141, 0.488282, 1)
BYTE_SCALES_MV = (0.244141, 0.488282, 1, 2, 4, 8, 10)
MAPPED_OFFSETS = {26, 27, 28, 29, 352, 412, 413}
TEST_NAMES = {
    "alium": ("paired-alium-qg-jun15.dtsi", "paired-alium-gen4-jun15.dtsi"),
    "mlp": ("paired-mlp-qg-sept28.dtsi", "paired-mlp-gen4-sept24.dtsi"),
}


def load_pair(folder, qg_name, gen4_name):
    source = (folder / qg_name).read_bytes()
    tables = parse_qg_luts(strip_comments(source.decode("utf-8-sig")))
    curves = {}
    for table in tables:
        name = table["name"]
        if name not in ("pc-temp-v1-lut", "pc-temp-v2-lut"):
            continue
        if name in curves:
            raise ValueError(f"{qg_name}: duplicate {name}")
        column = table["column_axis"]["values"].index(25)
        curves[name] = [
            (soc / 10000, row[column] / 10)
            for soc, row in zip(table["row_axis"]["values"], table["values"])
        ]
    if len(curves) != 2 or any(
        not points or any(not 0 <= soc <= 1 for soc, _ in points)
        for points in curves.values()
    ):
        raise ValueError(f"{qg_name}: expected two valid 25 C OCV curves")
    profile = load_profile(folder / gen4_name)
    if len(profile["payload"]) != 416:
        raise ValueError(f"{gen4_name}: expected a 416-byte Gen4 reference")
    return profile["payload"][:PROFILE_BYTES], curves, {
        "qg_file": qg_name,
        "qg_sha256": hashlib.sha256(source).hexdigest(),
        "gen4_file": gen4_name,
        "gen4_sha256": profile["source_sha256"],
        "gen4_payload_sha256": hashlib.sha256(profile["payload"]).hexdigest(),
    }


def decode(payload, offset, points, mode, byteorder, word_scale, byte_scale):
    if mode == "absolute_u16":
        return [
            int.from_bytes(payload[i:i + 2], byteorder) * word_scale
            for i in range(offset, offset + 2 * points, 2)
        ]
    anchor = int.from_bytes(payload[offset:offset + 2], byteorder) * word_scale
    result = [anchor]
    for value in payload[offset + 2:offset + points + 1]:
        if mode == "anchored_u8":
            result.append(anchor + value * byte_scale)
        else:
            delta = value - 256 if mode == "delta_i8" and value >= 128 else value
            result.append(result[-1] + delta * byte_scale)
    return result


def curve_metrics(knots, observations):
    residuals = []
    for soc, voltage in observations:
        position = soc * (len(knots) - 1)
        index = min(int(position), len(knots) - 2)
        fraction = position - index
        estimate = knots[index] + fraction * (knots[index + 1] - knots[index])
        residuals.append(estimate - voltage)
    return {
        "rmse_mV": math.sqrt(sum(x * x for x in residuals) / len(residuals)),
        "max_absolute_error_mV": max(map(abs, residuals)),
    }


def plausible(knots):
    return (
        2400 <= knots[0] < knots[-1] <= 4600
        and all(a <= b for a, b in zip(knots, knots[1:]))
    )


def probe(training, holdout):
    train_bytes, train_curves, _ = training
    holdout_bytes, holdout_curves, _ = holdout
    train_best, joint_best = {}, {}
    counts = {}
    for mode in ("absolute_u16", "anchored_u8", "delta_u8", "delta_i8"):
        counts[mode] = {"tested": 0, "plausible_alium": 0, "plausible_both": 0}
        byte_scales = (None,) if mode == "absolute_u16" else BYTE_SCALES_MV
        for points in POINT_COUNTS:
            width = 2 * points if mode == "absolute_u16" else points + 1
            for offset in range(PROFILE_BYTES - width + 1):
                if any(offset <= field < offset + width for field in MAPPED_OFFSETS):
                    continue
                for byteorder in ("little", "big"):
                    for word_scale in WORD_SCALES_MV:
                        for byte_scale in byte_scales:
                            args = offset, points, mode, byteorder, word_scale, byte_scale
                            train_knots = decode(train_bytes, *args)
                            other_knots = decode(holdout_bytes, *args)
                            for reverse in (False, True):
                                counts[mode]["tested"] += 1
                                left = train_knots[::-1] if reverse else train_knots
                                right = other_knots[::-1] if reverse else other_knots
                                if not plausible(left):
                                    continue
                                counts[mode]["plausible_alium"] += 1
                                other_plausible = plausible(right)
                                counts[mode]["plausible_both"] += int(other_plausible)
                                for branch, curve in train_curves.items():
                                    train = curve_metrics(left, curve)
                                    held = curve_metrics(right, holdout_curves[branch])
                                    joint = math.hypot(train["rmse_mV"], held["rmse_mV"]) / math.sqrt(2)
                                    candidate = {
                                        "model": mode,
                                        "byte_offset": offset,
                                        "knots": points,
                                        "word_byte_order": byteorder,
                                        "word_scale_mV": word_scale,
                                        "byte_scale_mV": byte_scale,
                                        "reverse_soc_order": reverse,
                                        "alium": train,
                                        "mlp": held,
                                        "mlp_passes_shape_filter": other_plausible,
                                        "joint_rmse_mV": joint,
                                    }
                                    if branch not in train_best or train["rmse_mV"] < train_best[branch]["alium"]["rmse_mV"]:
                                        train_best[branch] = candidate
                                    if other_plausible and (
                                        branch not in joint_best or joint < joint_best[branch]["joint_rmse_mV"]
                                    ):
                                        joint_best[branch] = candidate
    return {
        "counts": counts,
        "selected_on_alium_only": train_best,
        "selected_on_both_exploratory": joint_best,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference_folder", type=Path)
    args = parser.parse_args()
    try:
        alium = load_pair(args.reference_folder, *TEST_NAMES["alium"])
        mlp = load_pair(args.reference_folder, *TEST_NAMES["mlp"])
        result = probe(alium, mlp)
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps({
        "schema": "gen4-ocv-table-probe-v1",
        "sources": {"alium": alium[2], "mlp": mlp[2]},
        "scope": {
            "temperature_C": 25,
            "hypothesis": "Evenly spaced SOC knots, linear interpolation, fixed scales and no fitted terms",
            "shape_filter": "Nondecreasing with distinct endpoints between 2400 and 4600 mV; search filter only",
            "point_counts": POINT_COUNTS,
            "word_scales_mV": WORD_SCALES_MV,
            "byte_scales_mV": BYTE_SCALES_MV,
            "excluded_offsets": sorted(MAPPED_OFFSETS),
            "validation": "MLP uses the unchanged layout selected on Alium; its source characterization dates differ by four days",
        },
        **result,
        "gen4_profile_emitted": False,
        "safe_to_flash": False,
    }, indent=2))


if __name__ == "__main__":
    main()
