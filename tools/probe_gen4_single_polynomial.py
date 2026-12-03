#!/usr/bin/env python3
"""Evaluate bounded single-polynomial Gen4 OCV hypotheses against two pairs.

Select rankings on Alium 25 C V1/V2 separately and evaluate unchanged
offset, format, degree, stride, coefficient order, SOC coordinate and output
scale against MLP 25 C V1/V2. No gain, intercept or coefficients are fitted.
No profile bytes or device actions are produced.
"""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

DEGREES = (2, 3, 4, 5, 7, 9, 11)
OUTPUT_SCALES = (1.0, 0.001, 0.0001, 0.000001)
COORDINATES = (
    "soc_fraction", "one_minus_soc", "centered_soc", "negated_centered_soc",
    "soc_percent", "soc_255", "soc_10000",
)
ENCODINGS = (
    "legacy_implicit_one", "gen4_signed_mantissa",
    "ieee_binary16", "signed16", "unsigned16", "signed16_q10",
    "signed16_q15", "ieee_binary32",
)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_qg(path):
    raw = path.read_bytes()
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", raw.decode("utf-8"), flags=re.S)
    curves = {}
    for branch in ("v1", "v2"):
        block = re.search(
            r"qcom,pc-temp-" + branch + r"-lut\s*\{(.*?)\};", text, re.S
        ).group(1)

        def cells(prop):
            value = re.search(
                r"qcom," + prop + r"\s*=\s*(.*?);", block, re.S
            ).group(1)
            return [int(number) for number in re.findall(r"-?\d+", value)]

        temperatures = cells("lut-col-legend")
        soc = cells("lut-row-legend")
        values = cells("lut-data")
        if len(values) != len(soc) * len(temperatures):
            raise ValueError(f"{path}: invalid dimensions")
        index = temperatures.index(25)
        points = sorted(
            (point / 10000, values[row * len(temperatures) + index] / 10000)
            for row, point in enumerate(soc)
        )
        curves[branch] = {
            "soc": np.array([point[0] for point in points]),
            "ocv": np.array([point[1] for point in points]),
        }
    return curves, sha256(raw)


def read_gen4(path):
    raw = path.read_bytes()
    text = re.sub(r"/\*.*?\*/|//[^\n]*", "", raw.decode("utf-8"), flags=re.S)
    value = re.search(r"fg-profile-data\s*=\s*\[([^]]*)\]", text, re.S).group(1)
    payload = bytes.fromhex(value)
    if len(payload) != 416:
        raise ValueError(f"{path}: expected 416 bytes")
    return payload, {"source_sha256": sha256(raw), "payload_sha256": sha256(payload)}


def coordinates(soc, convention):
    return {
        "soc_fraction": soc,
        "one_minus_soc": 1 - soc,
        "centered_soc": 2 * soc - 1,
        "negated_centered_soc": 1 - 2 * soc,
        "soc_percent": 100 * soc,
        "soc_255": 255 * soc,
        "soc_10000": 10000 * soc,
    }[convention]


def word_size(encoding):
    return 4 if encoding == "ieee_binary32" else 2


def decode_words(words, encoding):
    if encoding == "ieee_binary32":
        return words.astype(np.uint32).view(np.float32).astype(np.float64)
    if encoding == "ieee_binary16":
        return words.astype(np.uint16).view(np.float16).astype(np.float64)
    if encoding == "legacy_implicit_one":
        sign = np.where(words & 0x400, -1.0, 1.0)
        return sign * (1 + (words & 0x3ff) / 1024) * np.exp2((words >> 11) - 15)
    if encoding == "gen4_signed_mantissa":
        exponent = words >> 11
        exponent = np.where(exponent & 16, exponent - 32, exponent)
        mantissa = words & 0x7ff
        mantissa = np.where(mantissa & 0x400, mantissa - 2048, mantissa)
        return mantissa * np.exp2(exponent - 9)
    signed = np.where(words & 0x8000, words - 65536, words).astype(np.float64)
    if encoding == "signed16":
        return signed
    if encoding == "signed16_q10":
        return signed / 1024
    if encoding == "signed16_q15":
        return signed / 32768
    return words.astype(np.float64)


def all_coefficient_windows(payload, encoding, byteorder, degree, stride):
    width = word_size(encoding)
    last_distance = degree * stride * width
    starts = list(range(len(payload) - last_distance - width + 1))
    words = np.array([
        [int.from_bytes(
            payload[start + index * stride * width:start + index * stride * width + width],
            byteorder
        ) for index in range(degree + 1)]
        for start in starts
    ], dtype=np.int64)
    return starts, decode_words(words, encoding)


def predict(coefficients, values, reverse):
    ordered = coefficients[:, ::-1] if reverse else coefficients
    predicted = np.zeros((len(coefficients), len(values)), dtype=np.float64)
    for coefficient in ordered[:, ::-1].T:
        predicted = predicted * values[None, :] + coefficient[:, None]
    return predicted


def metrics(predicted, actual):
    residual = predicted - actual
    rmse = np.sqrt(np.mean(residual * residual, axis=1))
    return np.where(np.isfinite(rmse), rmse, np.inf)


def diagnostic(predicted, actual):
    delta = predicted - actual
    return {
        "rmse_mV": float(np.sqrt(np.mean(delta ** 2)) * 1000),
        "max_absolute_error_mV": float(np.max(np.abs(delta)) * 1000),
        "predicted_min_V": float(np.min(predicted)),
        "predicted_max_V": float(np.max(predicted)),
        "residuals_mV": [float(x) for x in delta * 1000],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("work/gen4-research"))
    parser.add_argument("--output", type=Path, default=Path("work/gen4-research/expanded-ocv/results.json"))
    args = parser.parse_args()
    pairs = {
        "alium": ("paired-alium-qg-jun15.dtsi", "paired-alium-gen4-jun15.dtsi"),
        "mlp": ("paired-mlp-qg-sept28.dtsi", "paired-mlp-gen4-sept24.dtsi"),
    }
    curves, payloads, provenance = {}, {}, {}
    for name, (qg_name, gen4_name) in pairs.items():
        curves[name], qg_hash = read_qg(args.root / qg_name)
        payloads[name], hashes = read_gen4(args.root / gen4_name)
        provenance[name] = {"qg": qg_name, "qg_sha256": qg_hash, "gen4": gen4_name, **hashes}
    for branch in ("v1", "v2"):
        if not np.array_equal(curves["alium"][branch]["soc"], curves["mlp"][branch]["soc"]):
            raise ValueError("Pairs use different SOC coordinates")
    ranked = {"v1": [], "v2": []}
    exploratory_joint = {"v1": [], "v2": []}
    filtered_ranked = {"v1": [], "v2": []}
    filtered_joint = {"v1": [], "v2": []}
    best_per_degree = {"v1": {}, "v2": {}}
    candidates_per_branch = 0
    semantic_candidates_per_branch = 0
    with np.errstate(over="ignore", invalid="ignore"):
        for encoding, byteorder, degree, stride in itertools.product(
            ENCODINGS, ("little", "big"), DEGREES, (1, 2)
        ):
            starts, alium_coefficients = all_coefficient_windows(
                payloads["alium"], encoding, byteorder, degree, stride
            )
            _, mlp_coefficients = all_coefficient_windows(
                payloads["mlp"], encoding, byteorder, degree, stride
            )
            width = word_size(encoding)
            consumed = [
                {start + index * stride * width + byte
                 for index in range(degree + 1) for byte in range(width)}
                for start in starts
            ]
            known_fields = {26, 27, 28, 29, 412, 413}
            semantic_allowed = np.array([
                not bool(addresses & known_fields) for addresses in consumed
            ])
            for reverse, coordinate, scale in itertools.product(
                (False, True), COORDINATES, OUTPUT_SCALES
            ):
                candidates_per_branch += len(starts)
                semantic_candidates_per_branch += int(np.sum(semantic_allowed))
                for branch in ("v1", "v2"):
                    soc = curves["alium"][branch]["soc"]
                    x = coordinates(soc, coordinate)
                    train = predict(alium_coefficients, x, reverse) * scale
                    holdout = predict(mlp_coefficients, x, reverse) * scale
                    training_errors = metrics(train, curves["alium"][branch]["ocv"])
                    holdout_errors = metrics(holdout, curves["mlp"][branch]["ocv"])

                    def make_row(index):
                        return {
                            "encoding": encoding, "byteorder": byteorder,
                            "degree": degree, "word_stride": stride,
                            "coefficient_order": "descending" if reverse else "ascending",
                            "soc_coordinate": coordinate, "output_scale_to_V": scale,
                            "offset_bytes": starts[index],
                            "training_rmse_mV": float(training_errors[index] * 1000),
                            "heldout_mlp_rmse_mV": float(holdout_errors[index] * 1000),
                            "known_rslow_overlap": bool(consumed[index] & {26, 27, 28, 29}),
                            "known_capacity_overlap": bool(consumed[index] & {412, 413}),
                            "rslow_config_byte_352_consumed": 352 in consumed[index],
                        }

                    train_index = int(np.argmin(training_errors))
                    if np.isfinite(training_errors[train_index]):
                        row = make_row(train_index)
                        ranked[branch].append(row)
                        degree_best = best_per_degree[branch].get(str(degree))
                        if degree_best is None or row["training_rmse_mV"] < degree_best["training_rmse_mV"]:
                            best_per_degree[branch][str(degree)] = row
                    joint_errors = np.sqrt((training_errors ** 2 + holdout_errors ** 2) / 2)
                    joint_index = int(np.argmin(joint_errors))
                    if np.isfinite(joint_errors[joint_index]):
                        row = make_row(joint_index)
                        row["joint_exploratory_rmse_mV"] = float(joint_errors[joint_index] * 1000)
                        exploratory_joint[branch].append(row)
                    filtered_train_errors = np.where(semantic_allowed, training_errors, np.inf)
                    filtered_train_index = int(np.argmin(filtered_train_errors))
                    if np.isfinite(filtered_train_errors[filtered_train_index]):
                        filtered_ranked[branch].append(make_row(filtered_train_index))
                    filtered_joint_errors = np.where(semantic_allowed, joint_errors, np.inf)
                    filtered_joint_index = int(np.argmin(filtered_joint_errors))
                    if np.isfinite(filtered_joint_errors[filtered_joint_index]):
                        row = make_row(filtered_joint_index)
                        row["joint_exploratory_rmse_mV"] = float(filtered_joint_errors[filtered_joint_index] * 1000)
                        filtered_joint[branch].append(row)
            if degree == 11 and stride == 2:
                print(f"Finished {encoding} {byteorder}", file=sys.stderr, flush=True)

    def evaluate_selected(row, branch, profile):
        width = word_size(row["encoding"])
        start = row["offset_bytes"]
        words = np.array([[
            int.from_bytes(payloads[profile][
                start + index * row["word_stride"] * width:
                start + index * row["word_stride"] * width + width
            ], row["byteorder"]) for index in range(row["degree"] + 1)
        ]], dtype=np.int64)
        coefficients = decode_words(words, row["encoding"])
        values = coordinates(curves[profile][branch]["soc"], row["soc_coordinate"])
        predicted = predict(coefficients, values, row["coefficient_order"] == "descending")[0] * row["output_scale_to_V"]
        return diagnostic(predicted, curves[profile][branch]["ocv"])

    for branch in ("v1", "v2"):
        ranked[branch].sort(key=lambda row: row["training_rmse_mV"])
        ranked[branch] = ranked[branch][:30]
        exploratory_joint[branch].sort(key=lambda row: row["joint_exploratory_rmse_mV"])
        exploratory_joint[branch] = exploratory_joint[branch][:10]
        filtered_ranked[branch].sort(key=lambda row: row["training_rmse_mV"])
        filtered_ranked[branch] = filtered_ranked[branch][:30]
        filtered_joint[branch].sort(key=lambda row: row["joint_exploratory_rmse_mV"])
        filtered_joint[branch] = filtered_joint[branch][:10]
        for row in ranked[branch][:3]:
            row["alium_diagnostic"] = evaluate_selected(row, branch, "alium")
            row["mlp_heldout_diagnostic"] = evaluate_selected(row, branch, "mlp")
        for row in filtered_ranked[branch][:3] + filtered_joint[branch][:1]:
            row["alium_diagnostic"] = evaluate_selected(row, branch, "alium")
            row["mlp_heldout_diagnostic"] = evaluate_selected(row, branch, "mlp")
    output = {
        "schema": "gen4-expanded-single-polynomial-scan-v1",
        "runtime": {"python": sys.version.split()[0], "numpy": np.__version__},
        "provenance": provenance,
        "degrees": list(DEGREES), "encodings": list(ENCODINGS),
        "word_strides": [1, 2], "byte_orders": ["little", "big"],
        "offset_alignment": "every byte offset",
        "soc_coordinates": list(COORDINATES),
        "output_scales_to_V": list(OUTPUT_SCALES),
        "candidates_per_branch": candidates_per_branch,
        "semantic_candidates_per_branch": semantic_candidates_per_branch,
        "semantic_exclusion": {
            "rule": "Exclude actual consumed coefficient bytes overlapping known Rslow bytes 26:30 or capacity bytes 412:414",
            "excluded_byte_offsets": [26, 27, 28, 29, 412, 413],
            "tracked_but_not_excluded": "Known Rslow configuration byte 352 overlap",
        },
        "temperature_C": 25,
        "selection": "Alium only, independently for V1 and V2; same selected hypothesis evaluated on MLP",
        "free_fitted_numeric_parameters": 0,
        "nonfinite_result_representation": "null",
        "training_rankings": ranked,
        "best_training_per_degree": best_per_degree,
        "joint_exploratory_rankings": exploratory_joint,
        "semantic_filtered_training_rankings": filtered_ranked,
        "semantic_filtered_joint_exploratory_rankings": filtered_joint,
        "limitations": [
            "Finite single-polynomial hypothesis family; encoded compressed or piecewise models remain outside this scan.",
            "The MLP QG and Gen4 characterization names differ by four days.",
            "Alium's matched characterization name and date do not provide the raw laboratory source file.",
            "A low fit error alone cannot establish SRAM semantic identity or physical-pack calibration.",
            "The Gen4 generic float decoder is not invoked for profile OCV coefficients in the inspected driver; all tested coefficient formats are hypotheses.",
        ],
        "safe_to_flash": False, "gen4_profile_emitted": False,
    }
    def finite_json(value):
        if isinstance(value, float) and not math.isfinite(value):
            return None
        if isinstance(value, dict):
            return {key: finite_json(item) for key, item in value.items()}
        if isinstance(value, list):
            return [finite_json(item) for item in value]
        return value

    output = finite_json(output)
    if str(args.output) == "-":
        print(json.dumps(output, indent=2, allow_nan=False))
        return
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "candidates_per_branch": candidates_per_branch,
        "best": {branch: ranked[branch][0] for branch in ("v1", "v2")},
        "best_joint": {branch: exploratory_joint[branch][0] for branch in ("v1", "v2")},
        "output": str(args.output),
    }, allow_nan=False))


if __name__ == "__main__":
    main()
