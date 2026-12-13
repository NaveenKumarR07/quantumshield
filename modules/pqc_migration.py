"""Module 5: Post-Quantum Cryptography (PQC) & Migration Checklist.

Covers NIST FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), and FIPS 205 (SLH-DSA),
explains asymmetric replacement vs. symmetric AES-256 scaling, and provides an
interactive migration checklist with completion tracking.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import pandas as pd
import streamlit as st

from utils.explanations import (
    render_educational_sections,
    render_interpretation_and_math,
    render_module_header,
)


@dataclass(frozen=True)
class ChecklistItem:
    item_id: str
    phase: str
    task: str
    rationale: str


MIGRATION_CHECKLIST: List[ChecklistItem] = [
    ChecklistItem(
        "inv_1",
        "1. Discovery & CBOM",
        "Inventory all RSA, ECC, and DH usage across TLS endpoints, APIs, VPNs, and PKI.",
        "Identifies every Shor-vulnerable asymmetric dependency before migration begins.",
    ),
    ChecklistItem(
        "inv_2",
        "1. Discovery & CBOM",
        "Generate a Cryptographic Bill of Materials (CBOM) for libraries, HSMs, and third-party SaaS.",
        "Tracks which OpenSSL/BoringSSL/HSM versions support FIPS 203/204/205.",
    ),
    ChecklistItem(
        "inv_3",
        "1. Discovery & CBOM",
        "Audit symmetric ciphers (identify AES-128 vs. AES-256 and SHA-256 vs. SHA-384/512).",
        "Confirms symmetric primitives meet post-quantum 128-bit security margins.",
    ),
    ChecklistItem(
        "risk_1",
        "2. Risk & HNDL Prioritization",
        "Classify datasets by confidentiality shelf-life (Harvest-Now-Decrypt-Later exposure).",
        "Data needing >10–15 years of secrecy is at immediate HNDL risk today.",
    ),
    ChecklistItem(
        "risk_2",
        "2. Risk & HNDL Prioritization",
        "Rank high-value systems (root CAs, firmware signing, identity providers, financial traffic).",
        "Long-lived roots of trust take longest to rotate across devices.",
    ),
    ChecklistItem(
        "arch_1",
        "3. Crypto-Agility & Hybrid Pilots",
        "Enable hybrid key exchange (e.g., X25519 + ML-KEM-768) in non-production TLS 1.3 pilots.",
        "Combines classical security with FIPS 203 quantum resistance during transition.",
    ),
    ChecklistItem(
        "arch_2",
        "3. Crypto-Agility & Hybrid Pilots",
        "Benchmark certificate/handshake packet sizes for ML-DSA-65 and SLH-DSA in target networks.",
        "PQC keys and signatures are larger than RSA/ECDSA and can affect MTU/latency.",
    ),
    ChecklistItem(
        "sym_1",
        "4. Symmetric & Key Management",
        "Standardize bulk encryption on AES-256-GCM (or ChaCha20-Poly1305) for long-term data.",
        "AES-256 preserves ≥128 bits of post-quantum security against Grover's algorithm.",
    ),
    ChecklistItem(
        "sym_2",
        "4. Symmetric & Key Management",
        "Verify key-derivation functions (HKDF-SHA-256/384) and hardware RNG entropy sources.",
        "Symmetric keys remain secure only with high-entropy generation and strong KDFs.",
    ),
    ChecklistItem(
        "gov_1",
        "5. Governance & Vendor Cutover",
        "Require PQC roadmaps (FIPS 203/204/205) in vendor procurement and HSM refresh cycles.",
        "Prevents buying hardware that cannot receive post-quantum firmware updates.",
    ),
    ChecklistItem(
        "gov_2",
        "5. Governance & Vendor Cutover",
        "Establish a deprecation schedule to retire standalone RSA-2048 and ECDSA P-256.",
        "Aligns enterprise cutover with NIST/CNSA 2.0 transition timelines.",
    ),
]


def compute_checklist_progress(checked_ids: Dict[str, bool]) -> tuple[int, int, float]:
    """Return (completed_count, total_count, completion_percentage)."""
    total = len(MIGRATION_CHECKLIST)
    completed = sum(1 for item in MIGRATION_CHECKLIST if checked_ids.get(item.item_id, False))
    pct = (completed / total) * 100.0 if total > 0 else 0.0
    return completed, total, pct


def render_module() -> None:
    """Render Module 5: Post-Quantum Cryptography & Migration Checklist."""
    render_module_header(
        title="Module 5: Post-Quantum Cryptography (NIST FIPS 203/204/205)",
        subtitle="Understand why RSA must be replaced, why AES-256 scales differently, and track an actionable enterprise PQC migration checklist.",
        badge="POST-QUANTUM MIGRATION • NIST STANDARDS",
    )

    render_educational_sections(
        introduction=(
            "Even before large-scale fault-tolerant quantum computers exist, adversaries can record encrypted RSA/ECDH traffic today "
            "and decrypt it once quantum hardware matures—a threat known as <strong>Harvest Now, Decrypt Later (HNDL)</strong>. "
            "On August 13, 2024, NIST finalized its first three federal Post-Quantum Cryptography (PQC) standards: "
            "<strong>FIPS 203 (ML-KEM)</strong>, <strong>FIPS 204 (ML-DSA)</strong>, and <strong>FIPS 205 (SLH-DSA)</strong>."
        ),
        simple_explanation=(
            "Think of migrating cryptography like replacing every lock in a city's infrastructure before a master key is invented. "
            "<strong>RSA and ECC locks</strong> can be picked by Shor's algorithm, so we must swap them for new quantum-resistant locks "
            "(lattice-based and hash-based math). <strong>AES locks</strong>, however, only need a thicker key (256 bits instead of 128 bits) "
            "to stay strong against Grover's algorithm."
        ),
        technical_explanation=(
            "<strong>FIPS 203 (ML-KEM / Kyber):</strong> Module-Lattice Key-Encapsulation Mechanism replacing RSA/ECDH key establishment.<br>"
            "<strong>FIPS 204 (ML-DSA / Dilithium):</strong> Module-Lattice Digital Signature Algorithm replacing RSA/ECDSA signatures.<br>"
            "<strong>FIPS 205 (SLH-DSA / SPHINCS+):</strong> Stateless Hash-Based Digital Signature Standard providing a conservative non-lattice backup.<br><br>"
            "Organizations discover RSA dependencies via automated TLS scanners, code/binary inspection, and a "
            "<strong>Cryptographic Bill of Materials (CBOM)</strong>, then deploy <em>hybrid</em> schemes (e.g., X25519 + ML-KEM-768) while upgrading symmetric encryption to AES-256."
        ),
    )

    # NIST Standards Table
    st.markdown("### Standardized NIST Post-Quantum Algorithms (2024)")
    nist_df = pd.DataFrame(
        [
            {
                "NIST Standard": "FIPS 203",
                "Algorithm": "ML-KEM (CRYSTALS-Kyber)",
                "Role": "Key Encapsulation (KEM)",
                "Underlying Math": "Module Learning With Errors (MLWE)",
                "Replaces": "RSA Key Transport, ECDH, DH",
                "Parameter Sets": "ML-KEM-512, ML-KEM-768, ML-KEM-1024",
            },
            {
                "NIST Standard": "FIPS 204",
                "Algorithm": "ML-DSA (CRYSTALS-Dilithium)",
                "Role": "Digital Signatures",
                "Underlying Math": "Module-LWE / Module-SIS",
                "Replaces": "RSA-PSS, PKCS#1 v1.5, ECDSA, EdDSA",
                "Parameter Sets": "ML-DSA-44, ML-DSA-65, ML-DSA-87",
            },
            {
                "NIST Standard": "FIPS 205",
                "Algorithm": "SLH-DSA (SPHINCS+)",
                "Role": "Stateless Hash Signatures",
                "Underlying Math": "Cryptographic Hash Functions (SHA-2 / SHAKE)",
                "Replaces": "RSA/ECDSA (conservative backup for root CAs/firmware)",
                "Parameter Sets": "SLH-DSA-128/192/256 (s & f variants)",
            },
        ]
    )
    st.dataframe(nist_df, use_container_width=True, hide_index=True)

    col_diff1, col_diff2 = st.columns(2, gap="medium")
    with col_diff1:
        st.warning(
            "**Why RSA Systems Must Migrate:** Shor's algorithm reduces factoring from sub-exponential to polynomial time $O((\\log N)^3)$. "
            "Increasing RSA key size (e.g., RSA-2048 → RSA-4096) only doubles the qubits/gates linearly—it cannot outrun Shor's algorithm."
        )
    with col_diff2:
        st.success(
            "**Why AES Is Treated Differently:** No known quantum algorithm exploits AES's internal algebraic rounds. "
            "Grover's algorithm only halves the brute-force exponent, so **AES-256** retains at least 128 bits of post-quantum security "
            "and requires no cipher replacement."
        )

    st.markdown("---")
    st.markdown("### 4. Input Section (Organization Profile & Interactive Migration Checklist)")

    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        org_current_asym = st.selectbox(
            "Current Asymmetric Baseline",
            options=["RSA-2048 / ECDSA P-256", "RSA-4096", "Hybrid PQC (X25519+ML-KEM)"],
            key="pqc_asym_select",
        )
    with col_p2:
        org_current_sym = st.selectbox(
            "Current Symmetric Baseline",
            options=["AES-128-GCM", "AES-256-GCM"],
            index=0,
            key="pqc_sym_select",
        )
    with col_p3:
        data_shelf_life = st.slider(
            "Data Confidentiality Lifetime (Years)",
            min_value=1,
            max_value=30,
            value=15,
            key="pqc_shelf_life",
        )

    st.markdown("#### Interactive Post-Quantum Migration Checklist")
    if "pqc_checklist_state" not in st.session_state:
        st.session_state["pqc_checklist_state"] = {item.item_id: False for item in MIGRATION_CHECKLIST}

    col_btn1, col_btn2, _ = st.columns([1, 1, 3])
    if col_btn1.button("Select All Tasks", key="pqc_select_all"):
        for item in MIGRATION_CHECKLIST:
            st.session_state["pqc_checklist_state"][item.item_id] = True
            st.session_state[f"chk_{item.item_id}"] = True
    if col_btn2.button("Reset Checklist", key="pqc_reset_all"):
        for item in MIGRATION_CHECKLIST:
            st.session_state["pqc_checklist_state"][item.item_id] = False
            st.session_state[f"chk_{item.item_id}"] = False

    phases = list(dict.fromkeys(item.phase for item in MIGRATION_CHECKLIST))
    for phase in phases:
        with st.expander(phase, expanded=True):
            for item in [i for i in MIGRATION_CHECKLIST if i.phase == phase]:
                checked = st.checkbox(
                    f"**{item.task}**",
                    value=st.session_state["pqc_checklist_state"].get(item.item_id, False),
                    help=item.rationale,
                    key=f"chk_{item.item_id}",
                )
                st.session_state["pqc_checklist_state"][item.item_id] = checked
                st.caption(f"Why it matters: {item.rationale}")

    st.markdown("### 5. Execute Readiness Assessment")
    run_pqc = st.button("Evaluate PQC Readiness & Migration Plan", type="primary", key="run_pqc_btn")
    if run_pqc or "pqc_evaluated" not in st.session_state:
        st.session_state["pqc_evaluated"] = True

    completed, total, pct = compute_checklist_progress(st.session_state["pqc_checklist_state"])

    st.markdown("### 6. Actual Output (Migration Progress & Risk Assessment)")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Checklist Completion", f"{completed} / {total}", delta=f"{pct:.0f}%")
    m2.metric(
        "HNDL Exposure Risk",
        "HIGH" if (org_current_asym != "Hybrid PQC (X25519+ML-KEM)" and data_shelf_life >= 10) else "MODERATE/LOW",
    )
    m3.metric(
        "Symmetric Readiness",
        "READY (AES-256)" if org_current_sym == "AES-256-GCM" else "UPGRADE TO AES-256",
    )
    m4.metric(
        "Target Asymmetric Suite",
        "ML-KEM-768 + ML-DSA-65",
    )

    st.progress(pct / 100.0, text=f"Overall Post-Quantum Migration Progress: {pct:.1f}% ({completed} of {total} milestones)")

    render_interpretation_and_math(
        interpretation=(
            f"With <strong>{completed}/{total}</strong> migration tasks complete ({pct:.1f}%), your cryptographic posture uses "
            f"<code>{org_current_asym}</code> and <code>{org_current_sym}</code> for data with a <strong>{data_shelf_life}-year</strong> "
            "secrecy lifetime. "
            + (
                "Because your data must remain confidential for ≥10 years and still relies on classical RSA/ECDSA, prioritize "
                "CBOM discovery and hybrid ML-KEM-768 pilots immediately to mitigate Harvest-Now-Decrypt-Later risk."
                if org_current_asym != "Hybrid PQC (X25519+ML-KEM)" and data_shelf_life >= 10
                else "Continue executing hybrid testing, vendor HSM verification, and legacy RSA decommissioning."
            )
        ),
        math_markdown=(
            "NIST FIPS 203 and 204 base their security on the hardness of the **Module Learning With Errors (MLWE)** problem over "
            "polynomial rings $R_q = \\mathbb{Z}_q[X]/(X^n + 1)$, where recovering secret vector $\\mathbf{s}$ from noisy lattice samples "
            "has no known polynomial-time quantum period-finding shortcut."
        ),
        math_latex=r"\mathbf{b} = \mathbf{A}\mathbf{s} + \mathbf{e} \pmod{q}, \qquad \mathbf{A} \in R_q^{k \times k},\; \mathbf{s}, \mathbf{e} \leftarrow \chi",
    )
