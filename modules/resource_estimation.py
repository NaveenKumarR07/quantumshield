"""Module 4: Quantum Resource Estimation and Comparison.

Central research component comparing RSA-2048, AES-128, AES-192, and AES-256
across peer-reviewed literature and NIST standards, with interactive filters,
logarithmic Plotly visualizations, and transparent methodology notes.
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

import pandas as pd
import streamlit as st

from utils.charts import (
    plot_classical_vs_quantum_bits,
    plot_resource_metric_comparison,
    plot_space_time_tradeoff,
)
from utils.explanations import (
    render_educational_sections,
    render_interpretation_and_math,
    render_module_header,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_resource_datasets(data_dir: Path = DATA_DIR) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load and validate RSA and AES literature resource estimation CSV datasets."""
    rsa_path = data_dir / "rsa_estimates.csv"
    aes_path = data_dir / "aes_estimates.csv"

    rsa_df = pd.read_csv(rsa_path)
    aes_df = pd.read_csv(aes_path)

    for df in (rsa_df, aes_df):
        df["logical_qubits"] = pd.to_numeric(df["logical_qubits"], errors="coerce")
        df["physical_qubits"] = pd.to_numeric(df["physical_qubits"], errors="coerce")
        df["gate_count_numeric"] = pd.to_numeric(df["gate_count_numeric"], errors="coerce")
        df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")

    combined_df = pd.concat([rsa_df, aes_df], ignore_index=True)
    # Bubble size helper (purely visual scaling on log10 physical qubits or default)
    combined_df["bubble_size"] = combined_df["physical_qubits"].apply(
        lambda x: 18.0 if pd.isna(x) or x <= 0 else max(10.0, float(len(str(int(x)))) * 3.2)
    )
    return rsa_df, aes_df, combined_df


def build_complexity_summary_df(maxdepth_exp: int = 64) -> pd.DataFrame:
    """Build classical vs quantum log2 operation complexity summary for RSA-2048 & AES."""
    # RSA-2048 GNFS classical ~2^112 security; Shor Toffoli count ~2.7e9 ≈ 2^31.3
    # AES NIST MAXDEPTH model: quantum gate cost = 2^X / MAXDEPTH, bounded by query floor 2^(k/2)
    return pd.DataFrame(
        [
            {
                "Cipher": "RSA-2048",
                "Algorithm": "Shor's Period Finding",
                "Classical_Log2_Ops": 112.0,
                "Quantum_Log2_Ops": 31.3,  # ~2.7 billion Toffoli gates (Gidney & Ekerå 2021)
                "Security_Status": "BROKEN by fault-tolerant quantum computer",
            },
            {
                "Cipher": "AES-128",
                "Algorithm": f"Grover (MAXDEPTH=2^{maxdepth_exp})",
                "Classical_Log2_Ops": 128.0,
                "Quantum_Log2_Ops": float(max(64, 170 - maxdepth_exp)),
                "Security_Status": "REDUCED margin; migrate to AES-256 for long-term secrets",
            },
            {
                "Cipher": "AES-192",
                "Algorithm": f"Grover (MAXDEPTH=2^{maxdepth_exp})",
                "Classical_Log2_Ops": 192.0,
                "Quantum_Log2_Ops": float(max(96, 233 - maxdepth_exp)),
                "Security_Status": "SECURE (>2^96 quantum operations)",
            },
            {
                "Cipher": "AES-256",
                "Algorithm": f"Grover (MAXDEPTH=2^{maxdepth_exp})",
                "Classical_Log2_Ops": 256.0,
                "Quantum_Log2_Ops": float(max(128, 298 - maxdepth_exp)),
                "Security_Status": "QUANTUM-SAFE (≥128-bit post-quantum security)",
            },
        ]
    )


def render_module(rsa_df: pd.DataFrame, aes_df: pd.DataFrame, combined_df: pd.DataFrame) -> None:
    """Render Module 4: Quantum Resource Estimation & Comparison Dashboard."""
    render_module_header(
        title="Module 4: Quantum Resource Estimation & Literature Comparison",
        subtitle="Compare verified peer-reviewed quantum resource requirements across RSA-2048, AES-128, AES-192, and AES-256 using logarithmic visualizations.",
        badge="CENTRAL RESEARCH STUDY • LITERATURE BENCHMARK",
    )

    render_educational_sections(
        introduction=(
            "Asymptotic Big-O notation alone cannot tell us <em>when</em> or <em>with what hardware</em> a cryptosystem breaks. "
            "Fault-tolerant quantum computers must pay steep overheads for Quantum Error Correction (QEC) and magic state distillation. "
            "This research module aggregates primary published estimates—strictly distinguishing <strong>logical qubits</strong> from "
            "<strong>noisy physical qubits</strong>, and never inventing unreported metrics."
        ),
        simple_explanation=(
            "Think of <strong>logical qubits</strong> as clean, error-free workspace slots, and <strong>physical qubits</strong> "
            "as noisy hardware qubits bundled together (often hundreds or thousands per logical qubit) to catch errors continuously. "
            "Comparing papers side by side reveals a dramatic gap: RSA-2048 falls in ~<strong>2^31</strong> Toffoli gates (hours to days on future QEC machines), "
            "whereas AES-256 still requires <strong>2^128+</strong> sequential quantum steps."
        ),
        technical_explanation=(
            "Published estimates differ across studies because authors optimize different engineering axes: "
            "<strong>Gidney & Ekerå (2021)</strong> minimize runtime (8 hours) using 20M physical qubits; "
            "<strong>Gidney (2025)</strong> slashes physical qubits below 1M via yoked surface codes and magic state cultivation at the cost of ~5 days runtime; "
            "<strong>Gouzien & Sangouard (2021)</strong> offload storage to a multimode memory (13,436 processing qubits, 177 days). "
            "For AES, <strong>Grassl et al. (2016)</strong> minimize qubit width, whereas <strong>Jaques et al. (2020)</strong> minimize T-depth under NIST's <code>MAXDEPTH</code>."
        ),
    )

    st.markdown("---")
    st.markdown("### 4. Input Section (Interactive Comparison Filters & MAXDEPTH Parameter)")
    col_f1, col_f2, col_f3 = st.columns([2, 1, 1])
    with col_f1:
        selected_ciphers = st.multiselect(
            "Filter Cryptographic Primitives",
            options=["RSA-2048", "AES-128", "AES-192", "AES-256"],
            default=["RSA-2048", "AES-128", "AES-192", "AES-256"],
            key="res_cipher_filter",
        )
    with col_f2:
        maxdepth_exp = st.select_slider(
            "NIST MAXDEPTH Parameter (2^d)",
            options=[40, 64, 96],
            value=64,
            format_func=lambda x: f"2^{x}",
            help="NIST PQC security model bounds sequential circuit depth per machine to MAXDEPTH.",
            key="res_maxdepth_slider",
        )
    with col_f3:
        gate_scope_choice = st.selectbox(
            "Gate-Count Scope Filter",
            options=["Full Attack Only", "Single Oracle (r=1)", "All Reported"],
            index=0,
            help="Prevents accidentally comparing single-oracle T-gate counts (Jaques 2020) with full-attack totals.",
            key="res_gate_scope",
        )

    st.markdown("### 5. Execute Resource Analysis & Render Charts")
    run_cmp = st.button("Update Resource Comparison Dashboard", type="primary", key="run_resources_btn")
    if run_cmp or "res_initialized" not in st.session_state:
        st.session_state["res_initialized"] = True

    if not selected_ciphers:
        st.warning("Select at least one cryptographic primitive above to view charts and tables.")
        return

    filtered_df = combined_df[combined_df["target_cipher"].isin(selected_ciphers)].copy()

    st.markdown("### 6. Actual Output (Research-Backed Resource Dashboard)")

    # Top headline KPI cards
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("RSA-2048 Lowest Physical Qubits", "897,864", delta="Gidney 2025 (~5 days)")
    k2.metric("RSA-2048 Fastest 2D Grid", "8 hours", delta="20M qubits (Gidney-Ekerå 2021)")
    k3.metric("AES-128 Logical Qubits", "1,665 – 2,953", delta="No physical QEC sized")
    k4.metric("AES-256 Quantum Gate Floor", "> 2^145 – 2^234", delta="Practically Unbreakable")

    # Chart 1: Classical vs Quantum Search Complexity
    summary_df = build_complexity_summary_df(maxdepth_exp=maxdepth_exp)
    summary_df = summary_df[summary_df["Cipher"].isin(selected_ciphers)]
    st.plotly_chart(plot_classical_vs_quantum_bits(summary_df), use_container_width=True)

    # Chart 2 & 3: Logical Qubits vs Physical Qubits (Log Scale)
    c_left, c_right = st.columns(2, gap="medium")
    with c_left:
        st.plotly_chart(
            plot_resource_metric_comparison(
                filtered_df,
                metric_col="logical_qubits",
                title="Logical Qubit Comparison (Log Scale)",
                y_axis_title="Logical Qubits (log scale)",
                log_y=True,
            ),
            use_container_width=True,
        )
    with c_right:
        st.plotly_chart(
            plot_resource_metric_comparison(
                filtered_df,
                metric_col="physical_qubits",
                title="Physical Qubit Comparison (Only Where Reported by Sources)",
                y_axis_title="Physical Noisy Qubits (log scale)",
                log_y=True,
            ),
            use_container_width=True,
        )

    # Chart 4: Gate Count Comparison (scope-aware)
    if gate_scope_choice == "Full Attack Only":
        gate_df = filtered_df[filtered_df["gate_count_scope"].str.contains("Full Attack", na=False)]
        gate_title = "Full-Attack Quantum Gate / Toffoli / T-Gate Comparison (Log Scale)"
    elif gate_scope_choice == "Single Oracle (r=1)":
        gate_df = filtered_df[filtered_df["gate_count_scope"] == "Single Oracle (r=1)"]
        gate_title = "Single Grover Oracle (r=1) T-Gate Comparison (Jaques et al. 2020)"
    else:
        gate_df = filtered_df
        gate_title = "All Reported Quantum Gate Counts (Observe Scope Labels Carefully)"

    st.plotly_chart(
        plot_resource_metric_comparison(
            gate_df,
            metric_col="gate_count_numeric",
            title=gate_title,
            y_axis_title="Quantum Gate / Toffoli / T-Gate Count (log scale)",
            log_y=True,
        ),
        use_container_width=True,
    )

    # Chart 5: Multi-metric Resource Landscape
    st.plotly_chart(plot_space_time_tradeoff(filtered_df), use_container_width=True)

    # Full Verified Research Table
    st.markdown("#### Complete Literature Resource Table (With Full Provenance & Unreported Fields Left Blank)")
    table_cols = [
        "target_cipher",
        "short_citation",
        "year",
        "quantum_algorithm",
        "classical_complexity",
        "quantum_complexity",
        "logical_qubits",
        "physical_qubits",
        "qubit_scope",
        "gate_count_description",
        "estimated_runtime",
        "hardware_assumptions",
        "source_title",
        "authors_or_org",
        "source_url",
    ]
    st.dataframe(filtered_df[table_cols], use_container_width=True, hide_index=True)

    with st.expander("Why Do Estimates Differ Across Research Papers?", expanded=True):
        st.markdown(
            """
            1. **Space–Time Trade-offs (RSA-2048):** Gidney & Ekerå (2021) allocate parallel magic-state factories to finish in **8 hours** using **20M physical qubits**. Gidney (2025) replaces 2D factories with magic-state cultivation and yoked surface codes, cutting physical qubits by >20× to **897,864** while extending runtime to **~5 days**. Gouzien & Sangouard (2021) cut processing qubits to **13,436** by streaming states into a rare-earth multimode memory over **177 days**.
            2. **Logical vs. Physical Qubits (AES vs. RSA):** RSA papers typically model full 2D surface-code layouts (explicit physical qubits + wall-clock runtime). AES Grover papers (Grassl et al. 2016; Jaques et al. 2020) primarily report **logical qubits** and **Clifford+T gate counts** because the sequential depth (~$2^{64}$–$2^{128}$ iterations) makes unparallelized QEC runtime astronomically long.
            3. **NIST `MAXDEPTH` Constraint:** Grover's algorithm cannot be trivially parallelized like brute-force search—splitting $N$ keys across $P$ quantum computers only yields a $\\sqrt{P}$ speedup, pushing total quantum gate requirements back up toward $2^{106}$–$2^{234}$ gates depending on `MAXDEPTH`.
            """
        )

    render_interpretation_and_math(
        interpretation=(
            f"Under NIST's <code>MAXDEPTH = 2^{maxdepth_exp}</code> constraint, RSA-2048 sits at roughly <strong>2^31.3</strong> "
            "Toffoli gates (~2.7–6.5 billion gates, achievable in hours to days once ~1M–20M physical qubits with 0.1% error exist). "
            f"By contrast, AES-256 requires at least <strong>2^{max(128, 298 - maxdepth_exp)}</strong> quantum gate operations—"
            "over 90 orders of magnitude harder than RSA-2048."
        ),
        math_markdown=(
            "When parallelizing Grover across $P$ independent quantum processors under depth cap $D = \\mathrm{MAXDEPTH}$, "
            "each processor searches $N/P$ keys in $O(\\sqrt{N/P})$ depth, giving total quantum gate cost $G \\approx P \\cdot \\sqrt{N/P} \\cdot g_{\\text{oracle}} = \\sqrt{P \\cdot N} \\cdot g_{\\text{oracle}}$."
        ),
        math_latex=r"\text{RSA-2048 (Shor): } O((\log N)^3) \quad \text{vs.} \quad \text{AES-}k\text{ (Grover, } \mathrm{MAXDEPTH}=D\text{): } \Omega\!\left(\frac{2^{k} \cdot g_{\text{oracle}}^2}{D}\right)",
    )
