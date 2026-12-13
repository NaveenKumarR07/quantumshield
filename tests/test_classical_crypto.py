"""Automated tests for Module 1: Classical Cryptography."""

import pytest

from modules.classical_crypto import (
    rsa_oaep_max_bytes,
    run_aes_gcm_demo,
    run_rsa_oaep_demo,
)


def test_rsa_oaep_roundtrip_2048():
    msg = "QuantumShield RSA-2048 OAEP verification"
    result = run_rsa_oaep_demo(msg, key_bits=2048)
    assert result.verified_match is True
    assert result.decrypted_text == msg
    assert result.key_bits == 2048
    assert result.public_exponent == 65537
    assert result.max_plaintext_bytes == 190


def test_rsa_oaep_rejects_oversized_or_empty_input():
    with pytest.raises(ValueError):
        run_rsa_oaep_demo("   ", key_bits=2048)

    too_long = "A" * (rsa_oaep_max_bytes(1024) + 1)
    with pytest.raises(ValueError):
        run_rsa_oaep_demo(too_long, key_bits=1024)


@pytest.mark.parametrize("key_bits", [128, 256])
def test_aes_gcm_roundtrip_and_tamper_rejection(key_bits):
    msg = "Authenticated AES-GCM payload for QuantumShield"
    result = run_aes_gcm_demo(msg, key_bits=key_bits, aad_text="hdr-1")
    assert result.verified_match is True
    assert result.decrypted_text == msg
    assert len(result.key_hex) == key_bits // 4
    assert len(result.nonce_hex) == 24  # 12 bytes = 24 hex chars
    assert len(result.tag_hex) == 32    # 16 bytes = 32 hex chars
    assert result.tamper_rejected is True


def test_aes_gcm_rejects_empty_plaintext():
    with pytest.raises(ValueError):
        run_aes_gcm_demo("", key_bits=256)
