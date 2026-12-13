"""QuantumShield – Quantum Cryptography Risk Analyzer.

Main Streamlit application integrating all five research & simulation modules:
1. Classical Cryptography (RSA-OAEP & AES-GCM)
2. RSA Quantum Attack – Shor's Algorithm (Qiskit Aer N=15 + RSA-2048 Estimates)
3. AES Quantum Attack – Grover's Algorithm (Qiskit Aer + AES Scaling)
4. Quantum Resource Estimation & Literature Comparison
5. Post-Quantum Cryptography (NIST FIPS 203/204/205 & Migration Checklist)
"""

from __future__ import annotations

import os
import tempfile

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

import streamlit as st

from modules import (
    aes_grover,
    classical_crypto,
    pqc_migration,
    resource_estimation,
    rsa_shor,
)
from utils.charts import plot_classical_vs_quantum_bits
from utils.references import REFERENCES

st.set_page_config(
    page_title="QuantumShield – Quantum Cryptography Risk Analyzer",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    }
    code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }
    .stApp {
        background: radial-gradient(circle at top right, #13223D 0%, #0B1220 55%, #070C16 100%);
        color: #E2E8F0;
    }
    section[data-testid="stSidebar"] {
        background-color: #0D1628;
        border-right: 1px solid #1E2D4A;
    }
    .qs-hero {
        background: linear-gradient(135deg, #111A2E 0%, #162440 100%);
        border: 1px solid #1E3A5F;
        border-left: 4px solid #00E5FF;
        border-radius: 12px;
        padding: 1.4rem 1.6rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
    }
    .qs-badge {
        display: inline-block;
        background: rgba(0, 229, 255, 0.12);
        color: #00E5FF;
        border: 1px solid rgba(0, 229, 255, 0.35);
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        margin-bottom: 0.55rem;
    }
    .qs-hero-title {
        margin: 0.15rem 0 0.35rem 0;
        font-size: 1.75rem;
        font-weight: 700;
        color: #F8FAFC;
    }
    .qs-hero-sub {
        margin: 0;
        color: #94A3B8;
        font-size: 0.98rem;
        line-height: 1.5;
    }
    .qs-card {
        background-color: #111A2E;
        border: 1px solid #1E2D4A;
        border-radius: 10px;
        padding: 1.05rem 1.2rem;
        margin-bottom: 0.75rem;
        line-height: 1.6;
        color: #E2E8F0;
    }
    .qs-card-accent {
        border-left: 4px solid #38BDF8;
    }
    div[data-testid="stMetric"] {
        background-color: #111A2E;
        border: 1px solid #1E2D4A;
        border-radius: 10px;
        padding: 0.85rem 1rem;
    }
    div[data-testid="stMetricValue"] {
        color: #00E5FF;
        font-weight: 700;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def _load_cached_datasets():
    return resource_estimation.load_resource_datasets()


def _render_overview(rsa_df, aes_df, combined_df) -> None:
    st.markdown(
        """
        <div class="qs-hero">
            <span class="qs-badge">QUANTUM COMPUTING MICROPROJECT • RESEARCH & SIMULATION SUITE</span>
            <h1 class="qs-hero-title">QuantumShield – Quantum Cryptography Risk Analyzer</h1>
            <p class="qs-hero-sub">
                <strong>Study Title:</strong> When Will RSA and AES Break? A Reproducible Resource-Estimation Study and a Post-Quantum Migration Checklist
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("RSA-2048 Quantum Threat", "CRITICAL", delta="Shor's O((log N)^3)")
    k2.metric("Lowest RSA-2048 Estimate", "897,864 qubits", delta="Gidney 2025 (<1 week)")
    k3.metric("AES-256 Post-Quantum", "128-bit Safe", delta="Grover O(2^128) queries")
    k4.metric("NIST PQC Standards", "FIPS 203/204/205", delta="ML-KEM • ML-DSA • SLH-DSA")

    st.markdown("### Executive Research Thesis")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown(
            """
            <div class="qs-card qs-card-accent">
                <h4>Why RSA Breaks Catastrophically</h4>
                RSA relies on integer factorization. Peter Shor's quantum period-finding algorithm reduces factoring
                from sub-exponential classical time to <strong>polynomial time</strong>. Literature estimates show a
                fault-tolerant quantum computer with <strong>~898k to 20M noisy physical qubits</strong> (depending on runtime
                trade-offs and error-correction architecture) could break RSA-2048 in hours to days.
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            """
            <div class="qs-card qs-card-accent">
                <h4>Why AES-256 Remains Resilient</h4>
                Grover's search offers at most a <strong>quadratic speedup</strong> over unstructured brute force,
                halving the effective key exponent (AES-256 → 2^128 queries). Because each oracle call requires reversible
                AES round circuits and Grover's iterations execute sequentially under NIST's <code>MAXDEPTH</code> limits,
                doubling symmetric key size to <strong>AES-256</strong> maintains practical quantum resistance.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.plotly_chart(
        plot_classical_vs_quantum_bits(resource_estimation.build_complexity_summary_df(64)),
        use_container_width=True,
    )

    st.markdown("### Module Roadmap")
    st.markdown(
        """
        | Module | Core Demonstration | Primary Stack |
        | :--- | :--- | :--- |
        | **1. Classical Cryptography** | Working RSA-OAEP (SHA-256) & AES-128/256-GCM encryption, decryption, and 1-bit tamper rejection | `PyCryptodome` |
        | **2. RSA Quantum Attack (Shor)** | Live Qiskit Aer period-finding circuit factoring `N = 15` + RSA-2048 peer-reviewed estimates | `Qiskit`, `Qiskit Aer` |
        | **3. AES Quantum Attack (Grover)** | Live Qiskit Aer amplitude amplification (`2–5` qubits) + AES-128/192/256 `MAXDEPTH` scaling | `Qiskit`, `Qiskit Aer`, `Plotly` |
        | **4. Resource Estimation** | Interactive logarithmic comparison of logical qubits, physical qubits, gates, & hardware assumptions | `Pandas`, `Plotly` |
        | **5. Post-Quantum Migration** | NIST FIPS 203/204/205 roadmap, HNDL risk, and interactive PQC readiness checklist | `Streamlit` |
        """
    )


def _render_references() -> None:
    st.markdown(
        """
        <div class="qs-hero">
            <span class="qs-badge">PRIMARY SOURCES & STANDARDS</span>
            <h1 class="qs-hero-title">Research References & Documentation</h1>
            <p class="qs-hero-sub">
                All quantitative claims, gate counts, and migration standards in QuantumShield trace directly to the peer-reviewed literature and NIST specifications below.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for ref in REFERENCES:
        st.markdown(
            f"""
            <div class="qs-card">
                <span class="qs-badge">{ref.category}</span><br>
                <strong>{ref.title}</strong> ({ref.year})<br>
                <em>{ref.authors_or_org}</em> — {ref.venue}<br>
                {ref.summary}<br>
                <a href="{ref.url}" target="_blank">{ref.url}</a>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    rsa_df, aes_df, combined_df = _load_cached_datasets()

    with st.sidebar:
        st.markdown("## 🛡️ QuantumShield")
        st.caption("Quantum Cryptography Risk Analyzer")
        st.markdown("---")
        nav_choice = st.radio(
            "Navigation",
            options=[
                "Overview & Executive Summary",
                "Module 1: Classical Crypto (RSA & AES)",
                "Module 2: Shor's Algorithm (RSA)",
                "Module 3: Grover's Algorithm (AES)",
                "Module 4: Resource Estimation",
                "Module 5: PQC & Migration Checklist",
                "References & Citations",
            ],
            key="sidebar_navigation",
        )
        st.markdown("---")
        completed, total, pct = pqc_migration.compute_checklist_progress(
            st.session_state.get("pqc_checklist_state", {})
        )
        st.metric("PQC Checklist Progress", f"{completed}/{total} ({pct:.0f}%)")
        st.caption(
            "Live simulations use Qiskit AerSimulator on small scales (`N=15`, `2–5` qubits); "
            "RSA-2048 & AES-128/192/256 scales use cited peer-reviewed estimates."
        )

    if nav_choice == "Overview & Executive Summary":
        _render_overview(rsa_df, aes_df, combined_df)
    elif nav_choice == "Module 1: Classical Crypto (RSA & AES)":
        classical_crypto.render_module()
    elif nav_choice == "Module 2: Shor's Algorithm (RSA)":
        rsa_shor.render_module(rsa_df)
    elif nav_choice == "Module 3: Grover's Algorithm (AES)":
        aes_grover.render_module(aes_df)
    elif nav_choice == "Module 4: Resource Estimation":
        resource_estimation.render_module(rsa_df, aes_df, combined_df)
    elif nav_choice == "Module 5: PQC & Migration Checklist":
        pqc_migration.render_module()
    elif nav_choice == "References & Citations":
        _render_references()


if __name__ == "__main__":
    main()
