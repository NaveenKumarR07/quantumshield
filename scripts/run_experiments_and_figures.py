"""Reproducible experiment runner and figure generator for QuantumShield (ABL2 P24).

Runs fixed-seed Qiskit Aer experiments (ideal and depolarizing noise sweeps)
for Shor's N=15 period-finding and Grover's search, times classical RSA-OAEP
and AES-GCM baselines, saves raw metrics to data/experiment_results.json, and
renders publication-ready figures into assets/report_figures/.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import sys
import tempfile
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import qiskit
import qiskit_aer
from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError

from modules.aes_grover import build_grover_circuit, optimal_grover_iterations
from modules.classical_crypto import run_aes_gcm_demo, run_rsa_oaep_demo
from modules.resource_estimation import build_complexity_summary_df, load_resource_datasets
from modules.rsa_shor import VALID_BASES_N15, _extract_factors_from_r, build_shor_n15_circuit
from fractions import Fraction


FIG_DIR = ROOT / "assets" / "report_figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def wilson_ci(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """Compute Wilson 95% binomial confidence interval (in [0, 1])."""
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    denom = 1.0 + (z ** 2) / total
    center = (p + (z ** 2) / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z ** 2) / (4.0 * total)) / total)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def make_depolarizing_noise_model(p2: float) -> NoiseModel | None:
    """Construct a controlled Aer depolarizing + readout noise model."""
    if p2 <= 0.0:
        return None
    p1 = p2 / 10.0
    p_ro = p2
    nm = NoiseModel()
    err1 = depolarizing_error(p1, 1)
    err2 = depolarizing_error(p2, 2)
    ro = ReadoutError([[1 - p_ro, p_ro], [p_ro, 1 - p_ro]])
    nm.add_all_qubit_quantum_error(err1, ["u", "u1", "u2", "u3", "rx", "ry", "rz", "h", "x", "sx"])
    nm.add_all_qubit_quantum_error(err2, ["cx", "cz", "swap", "cp"])
    nm.add_all_qubit_readout_error(ro)
    return nm


def run_shor_experiments() -> dict:
    """Evaluate Shor N=15 across 20 seeds and a depolarizing noise sweep."""
    seeds = list(range(20))
    shots = 512
    noise_levels = [0.0, 0.001, 0.003, 0.005, 0.01, 0.02]

    # 1) Ideal multi-base evaluation
    ideal_bases = {}
    sim_ideal = AerSimulator()
    for base_a in VALID_BASES_N15:
        qc = build_shor_n15_circuit(base_a=base_a, n_count=8)
        t_qc = transpile(qc, sim_ideal, optimization_level=1)
        success_trials = 0
        mean_valid_shot_frac = []
        for s in seeds:
            counts = sim_ideal.run(t_qc, shots=shots, seed_simulator=20240 + s).result().get_counts()
            valid_shots = 0
            recovered = None
            for bitstr, cnt in counts.items():
                phase = int(bitstr, 2) / (2 ** 8)
                frac = Fraction(phase).limit_denominator(15)
                fac = _extract_factors_from_r(base_a, frac.denominator, 15)
                if fac == (3, 5):
                    valid_shots += cnt
                    if recovered is None:
                        recovered = fac
            if recovered == (3, 5):
                success_trials += 1
            mean_valid_shot_frac.append(valid_shots / shots)
        lo, hi = wilson_ci(success_trials, len(seeds))
        ideal_bases[str(base_a)] = {
            "depth": t_qc.depth(),
            "gates": sum(t_qc.count_ops().values()),
            "trial_recovery_rate": success_trials / len(seeds),
            "trial_ci95": [lo, hi],
            "mean_valid_shot_fraction": float(np.mean(mean_valid_shot_frac)),
        }

    # 2) Noise sweep for base a = 7, n_count = 6 (compact 10-qubit circuit for fast density/state simulation)
    qc_noise = build_shor_n15_circuit(base_a=7, n_count=6)
    shor_noise_rows = []
    for p2 in noise_levels:
        nm = make_depolarizing_noise_model(p2)
        sim = AerSimulator(noise_model=nm) if nm else AerSimulator()
        t_qc = transpile(qc_noise, sim, optimization_level=1, basis_gates=["u", "cx", "h", "x", "rz", "sx"] if nm else None)
        valid_fracs = []
        top_peak_recoveries = 0
        for s in seeds:
            counts = sim.run(t_qc, shots=shots, seed_simulator=20240 + s).result().get_counts()
            valid_shots = 0
            # Check whether the highest non-zero phase peak recovers (3, 5)
            non_zero = [(b, c) for b, c in counts.items() if int(b, 2) != 0]
            top_bit = max(non_zero, key=lambda kv: kv[1])[0] if non_zero else "000000"
            top_frac = Fraction(int(top_bit, 2) / (2 ** 6)).limit_denominator(15)
            if _extract_factors_from_r(7, top_frac.denominator, 15) == (3, 5):
                top_peak_recoveries += 1
            for b, cnt in counts.items():
                frac = Fraction(int(b, 2) / (2 ** 6)).limit_denominator(15)
                if _extract_factors_from_r(7, frac.denominator, 15) == (3, 5):
                    valid_shots += cnt
            valid_fracs.append(valid_shots / shots)
        lo, hi = wilson_ci(top_peak_recoveries, len(seeds))
        shor_noise_rows.append(
            {
                "p2": p2,
                "transpiled_depth": t_qc.depth(),
                "top_nonzero_peak_recovery_rate": top_peak_recoveries / len(seeds),
                "top_peak_ci95": [lo, hi],
                "mean_valid_shot_fraction": float(np.mean(valid_fracs)),
                "std_valid_shot_fraction": float(np.std(valid_fracs, ddof=1)),
            }
        )

    # Save representative ideal histogram for a=7, n_count=8, seed=42
    qc_rep = build_shor_n15_circuit(base_a=7, n_count=8)
    t_rep = transpile(qc_rep, sim_ideal, optimization_level=1)
    rep_counts = sim_ideal.run(t_rep, shots=1024, seed_simulator=42).result().get_counts()

    return {
        "shots_per_trial": shots,
        "num_seeds": len(seeds),
        "ideal_bases_n15": ideal_bases,
        "noise_sweep_a7_ncount6": shor_noise_rows,
        "representative_a7_counts": rep_counts,
        "qc_rep": qc_rep,
    }


def run_grover_experiments() -> dict:
    """Evaluate Grover n=3 and n=4 across 20 seeds and depolarizing noise sweep."""
    seeds = list(range(20))
    shots = 512
    noise_levels = [0.0, 0.001, 0.003, 0.005, 0.01, 0.02, 0.05]

    grover_noise = {}
    for n_qubits, target in [(3, "101"), (4, "1011")]:
        k_opt = optimal_grover_iterations(n_qubits)
        qc = build_grover_circuit(target_bitstring=target, iterations=k_opt)
        rows = []
        for p2 in noise_levels:
            nm = make_depolarizing_noise_model(p2)
            sim = AerSimulator(noise_model=nm) if nm else AerSimulator()
            t_qc = transpile(qc, sim, optimization_level=1, basis_gates=["u", "cx", "h", "x", "rz", "sx"] if nm else None)
            probs = []
            top_hits = 0
            for s in seeds:
                counts = sim.run(t_qc, shots=shots, seed_simulator=20240 + s).result().get_counts()
                probs.append(counts.get(target, 0) / shots)
                if max(counts.items(), key=lambda kv: kv[1])[0] == target:
                    top_hits += 1
            lo, hi = wilson_ci(top_hits, len(seeds))
            rows.append(
                {
                    "p2": p2,
                    "transpiled_depth": t_qc.depth(),
                    "mean_target_prob": float(np.mean(probs)),
                    "std_target_prob": float(np.std(probs, ddof=1)),
                    "top_state_hit_rate": top_hits / len(seeds),
                    "top_hit_ci95": [lo, hi],
                }
            )
        grover_noise[f"n{n_qubits}"] = rows

    # Representative n=3, target='101', k=2, 1024 shots
    qc_g3 = build_grover_circuit("101", iterations=2)
    sim_ideal = AerSimulator()
    rep_g3_counts = sim_ideal.run(transpile(qc_g3, sim_ideal), shots=1024, seed_simulator=42).result().get_counts()

    return {
        "shots_per_trial": shots,
        "num_seeds": len(seeds),
        "noise_sweep": grover_noise,
        "representative_n3_counts": rep_g3_counts,
        "qc_g3": qc_g3,
    }


def run_classical_benchmarks() -> dict:
    """Run timed RSA-OAEP and AES-GCM verifications."""
    rsa_results = {}
    for bits in (1024, 2048, 3072):
        t0 = time.perf_counter()
        res = run_rsa_oaep_demo("QuantumShield P24 Baseline", key_bits=bits)
        dt = time.perf_counter() - t0
        rsa_results[str(bits)] = {
            "runtime_s": round(dt, 4),
            "verified_match": res.verified_match,
            "max_oaep_bytes": res.max_plaintext_bytes,
        }
    aes_results = {}
    for bits in (128, 256):
        t0 = time.perf_counter()
        res = run_aes_gcm_demo("QuantumShield AES-GCM Baseline", key_bits=bits)
        dt = time.perf_counter() - t0
        aes_results[str(bits)] = {
            "runtime_s": round(dt, 5),
            "verified_match": res.verified_match,
            "tamper_rejected": res.tamper_rejected,
        }
    return {"rsa_oaep": rsa_results, "aes_gcm": aes_results}


def generate_report_figures(shor_data: dict, grover_data: dict) -> None:
    """Render clean high-DPI PNG figures for the PDF report and PPTX slides."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

    # Fig 1: Shor N=15 circuit diagram
    qc_shor = shor_data["qc_rep"]
    fig1, ax1 = plt.subplots(figsize=(10.5, 4.0))
    qc_shor.draw(output="mpl", ax=ax1, fold=-1)
    ax1.set_title("Shor's Period-Finding Circuit for N = 15, a = 7 (8 Counting + 4 Work Qubits)", fontsize=11, pad=10)
    fig1.tight_layout()
    fig1.savefig(FIG_DIR / "fig1_shor_circuit.png", dpi=300)
    plt.close(fig1)

    # Fig 2: Shor histogram + noise sensitivity
    fig2, (ax_l, ax_r) = plt.subplots(1, 2, figsize=(11.2, 4.2))
    counts = shor_data["representative_a7_counts"]
    items = sorted(counts.items(), key=lambda kv: kv[0])
    labels = [k for k, _ in items]
    probs = [v / 1024.0 for _, v in items]
    colors = ["#0284C7" if p > 0.1 else "#94A3B8" for p in probs]
    ax_l.bar(labels, probs, color=colors, edgecolor="#0F172A", linewidth=0.8)
    ax_l.set_title("Shor N=15, a=7 Ideal Output (1024 Shots)", fontsize=10.5)
    ax_l.set_xlabel("Counting Register Bitstring")
    ax_l.set_ylabel("Measured Probability")
    ax_l.set_ylim(0, 0.35)
    ax_l.grid(axis="y", linestyle="--", alpha=0.4)
    for lbl, p in zip(labels, probs):
        if p > 0.1:
            ax_l.text(lbl, p + 0.01, f"{p*100:.1f}%", ha="center", fontsize=8.5, fontweight="bold")

    sweep = shor_data["noise_sweep_a7_ncount6"]
    p2_vals = [r["p2"] * 100 for r in sweep]
    valid_means = [r["mean_valid_shot_fraction"] * 100 for r in sweep]
    valid_stds = [r["std_valid_shot_fraction"] * 100 for r in sweep]
    top_rates = [r["top_nonzero_peak_recovery_rate"] * 100 for r in sweep]
    ax_r.errorbar(p2_vals, valid_means, yerr=valid_stds, marker="o", color="#0284C7", linewidth=2, capsize=4, label="Valid Factor Shot Share (%)")
    ax_r.plot(p2_vals, top_rates, marker="s", linestyle="--", color="#D97706", linewidth=2, label="Top Non-Zero Peak Factor Recovery (%)")
    ax_r.set_title("Shor N=15 (a=7) Under Aer Depolarizing Noise (20 Seeds)", fontsize=10.5)
    ax_r.set_xlabel("Two-Qubit Gate Error Rate p2 (%)")
    ax_r.set_ylabel("Percentage (%)")
    ax_r.set_ylim(0, 108)
    ax_r.grid(True, linestyle="--", alpha=0.4)
    ax_r.legend(fontsize=8.5, loc="lower left")
    fig2.tight_layout()
    fig2.savefig(FIG_DIR / "fig2_shor_noise_and_hist.png", dpi=300)
    plt.close(fig2)

    # Fig 3: Grover histogram + noise sensitivity
    fig3, (ax_gl, ax_gr) = plt.subplots(1, 2, figsize=(11.2, 4.2))
    g_counts = grover_data["representative_n3_counts"]
    g_items = sorted(g_counts.items(), key=lambda kv: kv[0])
    g_labels = [k for k, _ in g_items]
    g_probs = [v / 1024.0 for _, v in g_items]
    g_colors = ["#059669" if k == "101" else "#94A3B8" for k in g_labels]
    ax_gl.bar(g_labels, g_probs, color=g_colors, edgecolor="#0F172A", linewidth=0.8)
    ax_gl.axhline(1 / 8, color="#DC2626", linestyle="--", linewidth=1.2, label="Classical Random Guess (12.5%)")
    ax_gl.set_title("Grover Search (n=3, target='101', k=2, 1024 Shots)", fontsize=10.5)
    ax_gl.set_xlabel("Measured Key Bitstring")
    ax_gl.set_ylabel("Measured Probability")
    ax_gl.set_ylim(0, 1.08)
    ax_gl.grid(axis="y", linestyle="--", alpha=0.4)
    ax_gl.legend(fontsize=8.5)

    for key, label, col, mkr in [("n3", "n = 3 qubits (k_opt = 2)", "#059669", "o"), ("n4", "n = 4 qubits (k_opt = 3)", "#7C3AED", "s")]:
        rows = grover_data["noise_sweep"][key]
        xs = [r["p2"] * 100 for r in rows]
        ys = [r["mean_target_prob"] * 100 for r in rows]
        es = [r["std_target_prob"] * 100 for r in rows]
        ax_gr.errorbar(xs, ys, yerr=es, marker=mkr, color=col, linewidth=2, capsize=4, label=label)
    ax_gr.axhline(12.5, color="#059669", linestyle=":", alpha=0.6, label="Random Baseline n=3 (12.5%)")
    ax_gr.axhline(6.25, color="#7C3AED", linestyle=":", alpha=0.6, label="Random Baseline n=4 (6.25%)")
    ax_gr.set_title("Grover Target Amplification Under Aer Noise (20 Seeds)", fontsize=10.5)
    ax_gr.set_xlabel("Two-Qubit Gate Error Rate p2 (%)")
    ax_gr.set_ylabel("Target State Probability (%)")
    ax_gr.set_ylim(0, 105)
    ax_gr.grid(True, linestyle="--", alpha=0.4)
    ax_gr.legend(fontsize=8, loc="upper right")
    fig3.tight_layout()
    fig3.savefig(FIG_DIR / "fig3_grover_hist_and_noise.png", dpi=300)
    plt.close(fig3)

    # Fig 4: Classical vs Quantum Attack Complexity + Literature Qubit/Gate Comparison
    rsa_df, aes_df, combined_df = load_resource_datasets()
    summary_df = build_complexity_summary_df(maxdepth_exp=64)

    fig4, (ax_c1, ax_c2) = plt.subplots(1, 2, figsize=(11.2, 4.3))
    x = np.arange(len(summary_df))
    w = 0.36
    ax_c1.bar(x - w / 2, summary_df["Classical_Log2_Ops"], width=w, color="#059669", label="Classical Cost (log2 ops)")
    ax_c1.bar(x + w / 2, summary_df["Quantum_Log2_Ops"], width=w, color="#DC2626", label="Quantum Cost (log2 ops, MAXDEPTH=2^64)")
    ax_c1.axhline(128, color="#0284C7", linestyle="--", linewidth=1.3, label="128-bit Security Floor")
    ax_c1.set_xticks(x)
    ax_c1.set_xticklabels(summary_df["Cipher"])
    ax_c1.set_ylabel("Attack Complexity (log2 operations)")
    ax_c1.set_ylim(0, 290)
    ax_c1.set_title("Classical vs. Quantum Security Margin", fontsize=10.5)
    ax_c1.grid(axis="y", linestyle="--", alpha=0.4)
    ax_c1.legend(fontsize=8)
    for idx, val in enumerate(summary_df["Quantum_Log2_Ops"]):
        ax_c1.text(idx + w / 2, val + 5, f"2^{val:.0f}", ha="center", fontsize=8, fontweight="bold", color="#991B1B")

    full_df = combined_df[combined_df["gate_count_scope"].str.contains("Full Attack", na=False)].copy()
    labels_res = [f"{r['target_cipher']}\n({r['short_citation']})" for _, r in full_df.iterrows()]
    vals_res = full_df["gate_count_numeric"].astype(float).tolist()
    bar_cols = ["#DC2626" if c == "RSA-2048" else "#0284C7" for c in full_df["target_cipher"]]
    ax_c2.bar(range(len(labels_res)), vals_res, color=bar_cols, edgecolor="#0F172A", linewidth=0.7)
    ax_c2.set_yscale("log")
    ax_c2.set_xticks(range(len(labels_res)))
    ax_c2.set_xticklabels(labels_res, rotation=24, ha="right", fontsize=7.5)
    ax_c2.set_ylabel("Full-Attack Gate / Toffoli / T-Gate Count (log)")
    ax_c2.set_title("Literature Full-Attack Gate Cost (Log Scale)", fontsize=10.5)
    ax_c2.grid(axis="y", linestyle="--", alpha=0.4)
    fig4.tight_layout()
    fig4.savefig(FIG_DIR / "fig4_complexity_and_resources.png", dpi=300)
    plt.close(fig4)


def main() -> None:
    shor_data = run_shor_experiments()
    grover_data = run_grover_experiments()
    classical_data = run_classical_benchmarks()
    generate_report_figures(shor_data, grover_data)

    # Strip QuantumCircuit objects before JSON serialization
    shor_json = {k: v for k, v in shor_data.items() if k != "qc_rep"}
    grover_json = {k: v for k, v in grover_data.items() if k != "qc_g3"}

    payload = {
        "environment": {
            "python_version": sys.version.split()[0],
            "qiskit_version": qiskit.__version__,
            "qiskit_aer_version": qiskit_aer.__version__,
        },
        "classical_benchmarks": classical_data,
        "shor_experiments": shor_json,
        "grover_experiments": grover_json,
    }
    out_json = ROOT / "data" / "experiment_results.json"
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved results to {out_json} and figures to {FIG_DIR}")


if __name__ == "__main__":
    main()
