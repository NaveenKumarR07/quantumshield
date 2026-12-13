"""Automated tests for Module 2 (Shor N=15), Module 4 (Resources), and Module 5 (PQC)."""

import pandas as pd
import pytest

from modules.pqc_migration import MIGRATION_CHECKLIST, compute_checklist_progress
from modules.resource_estimation import (
    build_complexity_summary_df,
    load_resource_datasets,
)
from modules.rsa_shor import VALID_BASES_N15, run_shor_n15_simulation


@pytest.mark.parametrize("base_a", VALID_BASES_N15)
def test_shor_n15_recovers_factors_3_and_5(base_a):
    res = run_shor_n15_simulation(base_a=base_a, n_count=8, shots=512, seed=42)
    assert res.recovered_factors == (3, 5)
    assert sum(res.counts.values()) == 512


def test_shor_rejects_non_coprime_base():
    with pytest.raises(ValueError):
        run_shor_n15_simulation(base_a=3, n_count=8, shots=512)


def test_resource_datasets_have_required_provenance_and_no_invented_physical_aes():
    rsa_df, aes_df, combined_df = load_resource_datasets()

    assert set(combined_df["target_cipher"].unique()) == {
        "RSA-2048",
        "AES-128",
        "AES-192",
        "AES-256",
    }

    required_cols = [
        "source_title",
        "authors_or_org",
        "year",
        "source_url",
        "hardware_assumptions",
        "qubit_scope",
    ]
    for col in required_cols:
        assert combined_df[col].notna().all(), f"Missing provenance in column {col}"

    # AES papers in our dataset do not report physical surface-code qubit counts
    assert aes_df["physical_qubits"].isna().all()
    assert rsa_df["physical_qubits"].notna().all()


def test_complexity_summary_maxdepth_scaling():
    df_64 = build_complexity_summary_df(maxdepth_exp=64)
    aes256_row = df_64[df_64["Cipher"] == "AES-256"].iloc[0]
    rsa_row = df_64[df_64["Cipher"] == "RSA-2048"].iloc[0]
    assert aes256_row["Quantum_Log2_Ops"] > 128
    assert rsa_row["Quantum_Log2_Ops"] < 40


def test_pqc_checklist_progress():
    all_false = {item.item_id: False for item in MIGRATION_CHECKLIST}
    done, total, pct = compute_checklist_progress(all_false)
    assert done == 0 and total == len(MIGRATION_CHECKLIST) and pct == 0.0

    all_true = {item.item_id: True for item in MIGRATION_CHECKLIST}
    done2, total2, pct2 = compute_checklist_progress(all_true)
    assert done2 == total2 and pct2 == 100.0
