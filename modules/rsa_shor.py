"""Module 2: RSA Quantum Attack — Shor's Algorithm.

Implements a genuine Qiskit + Qiskit Aer period-finding quantum circuit for
factoring N = 15, plus a literature-backed resource comparison for RSA-2048.
"""

from __future__ import annotations

import os

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

from dataclasses import dataclass
from fractions import Fraction
import math
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import pandas as pd
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit_aer import AerSimulator
import streamlit as st

from utils.charts import BG_COLOR, CARD_BG, TEXT_COLOR, plot_measurement_histogram
from utils.explanations import (
    render_educational_sections,
    render_interpretation_and_math,
    render_module_header,
)

VALID_BASES_N15 = (2, 4, 7, 8, 11, 13)


@dataclass(frozen=True)
class PhaseCandidate:
    bitstring: str
    counts: int
    probability: float
    decimal_value: int
    phase: float
    fraction_str: str
    candidate_r: int
    factors_found: Optional[Tuple[int, int]]


@dataclass
class ShorN15Result:
    base_a: int
    n_count: int
    shots: int
    circuit: QuantumCircuit
    transpiled_depth: int
    transpiled_gates: int
    counts: Dict[str, int]
    candidates: List[PhaseCandidate]
    recovered_factors: Optional[Tuple[int, int]]
    expected_period: int


def _amod15_gate(a: int) -> QuantumCircuit:
    """Build a reversible 4-qubit unitary gate for y -> (a * y) mod 15."""
    if a not in (1, 2, 4, 7, 8, 11, 13, 14):
        raise ValueError(f"Base {a} is not coprime to 15 or unsupported.")

    u = QuantumCircuit(4, name=f"×{a} mod 15")
    if a == 1:
        return u

    if a in (2, 13):
        # Multiply by 2 mod 15 (cyclic left bit shift in little-endian)
        u.swap(2, 3)
        u.swap(1, 2)
        u.swap(0, 1)
    elif a in (8, 7):
        # Multiply by 8 mod 15 (cyclic right bit shift)
        u.swap(0, 1)
        u.swap(1, 2)
        u.swap(2, 3)
    elif a in (4, 11):
        # Multiply by 4 mod 15 (shift by 2)
        u.swap(0, 2)
        u.swap(1, 3)

    if a in (7, 11, 13, 14):
        # Negate mod 15: y -> 15 - y (bitwise NOT on 4-bit states 1..14)
        u.x([0, 1, 2, 3])

    return u


def _qft_dagger_circuit(n: int) -> QuantumCircuit:
    """Construct an explicit inverse Quantum Fourier Transform on n qubits."""
    qc = QuantumCircuit(n, name="QFT†")
    for qubit in range(n // 2):
        qc.swap(qubit, n - qubit - 1)
    for j in range(n):
        for m in range(j):
            qc.cp(-math.pi / (2 ** (j - m)), m, j)
        qc.h(j)
    return qc


def build_shor_n15_circuit(base_a: int = 7, n_count: int = 8) -> QuantumCircuit:
    """Construct Shor's quantum period-finding circuit for factoring N = 15."""
    if base_a not in VALID_BASES_N15:
        raise ValueError(f"Base a must be in {VALID_BASES_N15} (coprime to 15 with nontrivial order).")
    if n_count < 4 or n_count > 10:
        raise ValueError("Counting register size n_count must be between 4 and 10 qubits.")

    counting_reg = QuantumRegister(n_count, name="count")
    work_reg = QuantumRegister(4, name="work")
    c_reg = ClassicalRegister(n_count, name="meas")
    qc = QuantumCircuit(counting_reg, work_reg, c_reg)

    # Put counting qubits in uniform superposition and work register in |1> (|0001>)
    qc.h(counting_reg)
    qc.x(work_reg[0])
    qc.barrier()

    # Controlled modular exponentiation: apply controlled-(a^(2^j) mod 15)
    for j in range(n_count):
        a_pow = pow(base_a, 2 ** j, 15)
        if a_pow != 1:
            u_gate = _amod15_gate(a_pow).to_gate(label=f"{base_a}^{2**j} mod 15")
            c_u_gate = u_gate.control(1)
            qc.append(c_u_gate, [counting_reg[j], *work_reg])

    qc.barrier()
    # Inverse QFT on counting register
    qc.append(_qft_dagger_circuit(n_count).to_instruction(label="QFT†"), counting_reg)
    qc.barrier()
    qc.measure(counting_reg, c_reg)
    return qc


def _extract_factors_from_r(base_a: int, r: int, modulus: int = 15) -> Optional[Tuple[int, int]]:
    """Use classical GCD post-processing on candidate period r to factor N."""
    if r <= 0 or r % 2 != 0:
        return None
    half_pow = pow(base_a, r // 2, modulus)
    if half_pow == modulus - 1:  # a^(r/2) == -1 (mod N) -> trivial
        return None
    f1 = math.gcd(half_pow - 1, modulus)
    f2 = math.gcd(half_pow + 1, modulus)
    for candidate in (f1, f2):
        if 1 < candidate < modulus:
            other = modulus // candidate
            return (min(candidate, other), max(candidate, other))
    return None


def _classical_order(a: int, n: int) -> int:
    """Compute multiplicative order of a mod n for reference comparison."""
    r = 1
    val = a % n
    while val != 1:
        val = (val * a) % n
        r += 1
    return r


def run_shor_n15_simulation(
    base_a: int = 7,
    n_count: int = 8,
    shots: int = 1024,
    seed: int = 42,
) -> ShorN15Result:
    """Simulate Shor's period-finding circuit for N = 15 on Qiskit AerSimulator."""
    if shots < 64 or shots > 20000:
        raise ValueError("Shots must be between 64 and 20,000.")

    qc = build_shor_n15_circuit(base_a=base_a, n_count=n_count)
    simulator = AerSimulator()
    t_qc = transpile(qc, simulator, optimization_level=1)
    job = simulator.run(t_qc, shots=shots, seed_simulator=seed)
    counts = job.result().get_counts()

    total_shots = sum(counts.values())
    sorted_counts = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)

    candidates: List[PhaseCandidate] = []
    recovered_factors: Optional[Tuple[int, int]] = None

    for bitstring, cnt in sorted_counts[:12]:
        decimal_val = int(bitstring, 2)
        phase = decimal_val / (2 ** n_count)
        frac = Fraction(phase).limit_denominator(15)
        factors = _extract_factors_from_r(base_a, frac.denominator, 15)
        if factors and recovered_factors is None:
            recovered_factors = factors
        candidates.append(
            PhaseCandidate(
                bitstring=bitstring,
                counts=cnt,
                probability=cnt / max(total_shots, 1),
                decimal_value=decimal_val,
                phase=phase,
                fraction_str=f"{frac.numerator}/{frac.denominator}",
                candidate_r=frac.denominator,
                factors_found=factors,
            )
        )

    return ShorN15Result(
        base_a=base_a,
        n_count=n_count,
        shots=shots,
        circuit=qc,
        transpiled_depth=t_qc.depth(),
        transpiled_gates=sum(t_qc.count_ops().values()),
        counts=counts,
        candidates=candidates,
        recovered_factors=recovered_factors,
        expected_period=_classical_order(base_a, 15),
    )


def _render_circuit_figure(qc: QuantumCircuit):
    """Draw the quantum circuit using matplotlib in dark theme."""
    fig, ax = plt.subplots(figsize=(11, 4.2))
    fig.patch.set_facecolor(CARD_BG)
    ax.set_facecolor(CARD_BG)
    qc.draw(
        output="mpl",
        ax=ax,
        fold=-1,
        style={
            "backgroundcolor": CARD_BG,
            "textcolor": TEXT_COLOR,
            "linecolor": "#64748B",
            "gatetextcolor": "#0B1220",
            "subfontsize": 9,
            "fontsize": 10,
        },
    )
    fig.tight_layout()
    return fig


def render_module(rsa_df: pd.DataFrame) -> None:
    """Render Module 2: RSA Quantum Attack — Shor's Algorithm."""
    render_module_header(
        title="Module 2: RSA Quantum Attack — Shor's Algorithm",
        subtitle="Simulate genuine quantum period-finding for N = 15 on Qiskit Aer, then examine peer-reviewed resource estimates required to threaten RSA-2048.",
        badge="SHOR'S ALGORITHM • QISKIT AER",
    )

    render_educational_sections(
        introduction=(
            "RSA's security relies on the belief that factoring a large composite integer <code>N = p × q</code> "
            "is computationally infeasible on classical computers. In 1994, Peter Shor proved that a fault-tolerant quantum computer "
            "can solve integer factorization in <strong>polynomial time</strong> by transforming factoring into modular period-finding."
        ),
        simple_explanation=(
            "Imagine a repeating musical rhythm hidden inside modular powers <code>a^x mod N</code>. "
            "A classical computer checks powers one by one. A quantum computer places all exponents into superposition, "
            "uses the <strong>Quantum Fourier Transform (QFT)</strong> to make the repeating frequency stand out as sharp peaks, "
            "and reads off the period <code>r</code> to split <code>N</code>."
        ),
        technical_explanation=(
            "Given coprime base <code>a</code>, Shor's circuit prepares an <code>n_count</code>-qubit phase estimation register "
            "in uniform superposition and applies controlled modular multipliers <code>U^(2^j)|y⟩ = |a^(2^j)·y mod N⟩</code>. "
            "Applying <code>QFT†</code> converts periodicity into measurable phases <code>s/r</code>, recovered via continued fractions "
            "and classical <code>gcd(a^(r/2) ± 1, N)</code>."
        ),
    )

    st.warning(
        "**Scope & Scientific Integrity Notice:** The live Qiskit Aer simulation below factors **N = 15** (4-bit modulus). "
        "We **cannot** factor RSA-2048 on a classical quantum simulator—doing so requires thousands of logical qubits and billions of "
        "fault-tolerant Toffoli gates, analyzed in the research-backed estimation section below."
    )

    st.markdown("---")
    st.markdown("### 4. Input Section (Shor's Period-Finding for N = 15)")
    col_i1, col_i2, col_i3 = st.columns(3)
    with col_i1:
        base_a = st.selectbox(
            "Coprime Base a (gcd(a, 15) = 1)",
            options=list(VALID_BASES_N15),
            index=2,  # default a = 7
            help="Choosing a=7 or a=2 gives period r=4; a=4 or a=11 gives period r=2.",
            key="shor_base_a",
        )
    with col_i2:
        n_count = st.slider(
            "Counting Register Qubits (Phase Precision)",
            min_value=4,
            max_value=8,
            value=8,
            step=2,
            help="More counting qubits increase phase resolution s/r (total qubits = n_count + 4 work qubits).",
            key="shor_n_count",
        )
    with col_i3:
        shots = st.select_slider(
            "AerSimulator Shots",
            options=[256, 512, 1024, 2048, 4096],
            value=1024,
            key="shor_shots",
        )

    st.markdown("### 5. Execute Quantum Period-Finding Circuit")
    if st.button("Build & Simulate Shor Circuit (N = 15)", type="primary", key="run_shor_btn"):
        try:
            with st.spinner("Transpiling and simulating Shor's circuit on Qiskit Aer..."):
                shor_res = run_shor_n15_simulation(base_a=int(base_a), n_count=int(n_count), shots=int(shots))
                st.session_state["shor_last_result"] = shor_res
        except Exception as exc:
            st.error(f"Simulation error: {exc}")

    res: Optional[ShorN15Result] = st.session_state.get("shor_last_result")
    if res is not None:
        st.markdown("### 6. Actual Output (Qiskit Aer Simulation)")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Target Modulus", "N = 15")
        m2.metric("Total Qubits", f"{res.n_count + 4} ({res.n_count}+4)")
        m3.metric("Expected Period (r)", str(res.expected_period))
        m4.metric("Transpiled Depth", str(res.transpiled_depth))
        m5.metric(
            "Extracted Factors",
            f"{res.recovered_factors[0]} × {res.recovered_factors[1]}" if res.recovered_factors else "Retry / Inspect",
        )

        # Measurement histogram
        peak_states = [c.bitstring for c in res.candidates if c.counts > res.shots * 0.05]
        fig_hist = plot_measurement_histogram(
            res.counts,
            title=f"Shor QPE Measurement Histogram (N = 15, a = {res.base_a}, {res.shots} shots)",
            highlight_states=peak_states,
            x_label="Measured Counting Register (Bitstring)",
        )
        st.plotly_chart(fig_hist, use_container_width=True)

        # Quantum circuit diagram
        with st.expander("Quantum Circuit Visualization (Qiskit Circuit Diagram)", expanded=True):
            try:
                circ_fig = _render_circuit_figure(res.circuit)
                st.pyplot(circ_fig, use_container_width=True)
                plt.close(circ_fig)
            except Exception as exc:
                st.code(str(res.circuit.draw(output="text")), language="text")
                st.caption(f"Rendered text circuit fallback ({exc}).")

        # Continued fractions post-processing table
        st.markdown("**Classical Post-Processing: Continued Fractions & Factor Extraction**")
        cand_df = pd.DataFrame(
            [
                {
                    "Measured Bitstring": c.bitstring,
                    "Shots": c.counts,
                    "Probability": f"{c.probability * 100:.2f}%",
                    "Phase φ = y / 2^n": f"{c.phase:.4f}",
                    "Continued Fraction s/r": c.fraction_str,
                    "Candidate Period r": c.candidate_r,
                    "Factors Found": f"{c.factors_found[0]} × {c.factors_found[1]}" if c.factors_found else "— (trivial or odd r)",
                }
                for c in res.candidates
            ]
        )
        st.dataframe(cand_df, use_container_width=True, hide_index=True)

        render_interpretation_and_math(
            interpretation=(
                f"For <strong>N = 15</strong> and <strong>a = {res.base_a}</strong>, the quantum circuit peaks sharply at "
                f"<code>{res.expected_period}</code> equally spaced phases <code>s/{res.expected_period}</code>. "
                "Note that <code>0000...</code> (phase <code>0</code>) always yields trivial <code>r = 1</code>, whereas nonzero peaks "
                f"(such as phase <code>1/{res.expected_period}</code> or <code>3/{res.expected_period}</code>) yield the true period "
                f"<code>r = {res.expected_period}</code> via continued fractions, recovering <strong>15 = 3 × 5</strong>."
            ),
            math_markdown=(
                "Shor's algorithm evaluates the order $r$ (smallest positive integer with $a^r \\equiv 1 \\pmod{N}$). "
                "When $r$ is even and $a^{r/2} \\not\\equiv -1 \\pmod{N}$, $a^r - 1 = (a^{r/2}-1)(a^{r/2}+1)$ is divisible by $N$, "
                "so $\\gcd$ reveals nontrivial prime factors."
            ),
            math_latex=r"|\psi\rangle \xrightarrow{\text{QFT}^\dagger} \sum_{s=0}^{r-1} \left|\frac{s}{r}\right\rangle, \qquad p, q = \gcd\!\left(a^{r/2} \pm 1,\, N\right)",
        )

    # ---------------- RSA-2048 LITERATURE ESTIMATES ----------------
    st.markdown("---")
    st.markdown("### RSA-2048 Fault-Tolerant Resource Estimates (Literature Comparison)")
    st.markdown(
        "Unlike the 4-bit `N = 15` simulation above, breaking **RSA-2048** requires fault-tolerant Quantum Error Correction (QEC). "
        "Below is a side-by-side comparison of published peer-reviewed and preprint estimates."
    )

    display_cols = [
        "short_citation",
        "year",
        "logical_qubits",
        "physical_qubits",
        "qubit_scope",
        "gate_count_description",
        "estimated_runtime",
        "hardware_assumptions",
        "source_url",
    ]
    rsa_view = rsa_df[display_cols].rename(
        columns={
            "short_citation": "Study",
            "year": "Year",
            "logical_qubits": "Logical Qubits",
            "physical_qubits": "Physical Qubits",
            "qubit_scope": "Qubit Metric Scope",
            "gate_count_description": "Gate / Toffoli Count",
            "estimated_runtime": "Estimated Runtime",
            "hardware_assumptions": "Hardware & QEC Assumptions",
            "source_url": "Source URL",
        }
    )
    st.dataframe(rsa_view, use_container_width=True, hide_index=True)
    st.caption(
        "Blank cells indicate values not reported as a single scalar in that paper (e.g., Gouzien & Sangouard 2021 "
        "report 13,436 physical processor qubits paired with a multimode quantum memory rather than a static 2D logical layout)."
    )
