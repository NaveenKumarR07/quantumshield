"""Module 1: Classical Cryptography (RSA-OAEP & AES-GCM).

Provides verified classical asymmetric (RSA with PKCS#1 OAEP + SHA-256)
and symmetric (AES-128 / AES-256 in GCM authenticated mode) primitives,
along with the Streamlit educational interface.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import Literal

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
import streamlit as st

from utils.explanations import (
    render_educational_sections,
    render_interpretation_and_math,
    render_module_header,
)

SUPPORTED_RSA_BITS = (1024, 2048, 3072)
SUPPORTED_AES_BITS = (128, 256)


@dataclass(frozen=True)
class RSADemoResult:
    key_bits: int
    public_exponent: int
    modulus_hex_preview: str
    max_plaintext_bytes: int
    plaintext: str
    ciphertext_b64: str
    ciphertext_hex_preview: str
    decrypted_text: str
    public_pem: str
    private_pem_preview: str
    verified_match: bool


@dataclass(frozen=True)
class AESDemoResult:
    key_bits: int
    key_hex: str
    nonce_hex: str
    aad_text: str
    plaintext: str
    ciphertext_b64: str
    tag_hex: str
    decrypted_text: str
    verified_match: bool
    tamper_rejected: bool


def rsa_oaep_max_bytes(key_bits: int) -> int:
    """Return max plaintext byte length for RSA PKCS#1 OAEP with SHA-256."""
    if key_bits not in SUPPORTED_RSA_BITS:
        raise ValueError(f"Unsupported RSA key size: {key_bits}. Choose from {SUPPORTED_RSA_BITS}.")
    key_bytes = key_bits // 8
    hash_len = SHA256.digest_size  # 32 bytes
    return key_bytes - 2 * hash_len - 2


def run_rsa_oaep_demo(plaintext: str, key_bits: int = 2048) -> RSADemoResult:
    """Generate an RSA key pair, encrypt plaintext via OAEP-SHA256, and decrypt it."""
    if not isinstance(plaintext, str) or not plaintext.strip():
        raise ValueError("Plaintext must be a non-empty string.")
    if key_bits not in SUPPORTED_RSA_BITS:
        raise ValueError(f"Unsupported RSA key size: {key_bits}. Choose from {SUPPORTED_RSA_BITS}.")

    plaintext_bytes = plaintext.encode("utf-8")
    max_bytes = rsa_oaep_max_bytes(key_bits)
    if len(plaintext_bytes) > max_bytes:
        raise ValueError(
            f"Plaintext is {len(plaintext_bytes)} bytes, exceeding the {max_bytes}-byte limit "
            f"for {key_bits}-bit RSA-OAEP (SHA-256). Use a shorter message or a larger key."
        )

    key = RSA.generate(key_bits)
    public_key = key.publickey()

    encryptor = PKCS1_OAEP.new(public_key, hashAlgo=SHA256)
    ciphertext = encryptor.encrypt(plaintext_bytes)

    decryptor = PKCS1_OAEP.new(key, hashAlgo=SHA256)
    recovered_bytes = decryptor.decrypt(ciphertext)
    decrypted_text = recovered_bytes.decode("utf-8")

    modulus_hex = format(key.n, "x")
    modulus_preview = f"{modulus_hex[:24]}...{modulus_hex[-24:]} ({len(modulus_hex) * 4} bits)"
    ct_hex = ciphertext.hex()
    ct_hex_preview = f"{ct_hex[:32]}...{ct_hex[-32:]}" if len(ct_hex) > 64 else ct_hex

    priv_pem = key.export_key().decode("ascii")
    priv_lines = priv_pem.splitlines()
    priv_preview = "\n".join(priv_lines[:3] + ["... (private key material redacted for display) ..."] + priv_lines[-2:])

    return RSADemoResult(
        key_bits=key_bits,
        public_exponent=key.e,
        modulus_hex_preview=modulus_preview,
        max_plaintext_bytes=max_bytes,
        plaintext=plaintext,
        ciphertext_b64=base64.b64encode(ciphertext).decode("ascii"),
        ciphertext_hex_preview=ct_hex_preview,
        decrypted_text=decrypted_text,
        public_pem=public_key.export_key().decode("ascii"),
        private_pem_preview=priv_preview,
        verified_match=(decrypted_text == plaintext),
    )


def run_aes_gcm_demo(
    plaintext: str,
    key_bits: Literal[128, 256] = 256,
    aad_text: str = "QuantumShield-Header",
) -> AESDemoResult:
    """Encrypt and authenticate plaintext using AES-GCM, then verify decryption and tamper detection."""
    if not isinstance(plaintext, str) or not plaintext.strip():
        raise ValueError("Plaintext must be a non-empty string.")
    if key_bits not in SUPPORTED_AES_BITS:
        raise ValueError(f"Unsupported AES key size: {key_bits}. Choose 128 or 256.")

    key = get_random_bytes(key_bits // 8)
    nonce = get_random_bytes(12)  # 96-bit nonce recommended by NIST SP 800-38D
    aad_bytes = aad_text.encode("utf-8") if aad_text else b""
    plaintext_bytes = plaintext.encode("utf-8")

    cipher_enc = AES.new(key, AES.MODE_GCM, nonce=nonce)
    if aad_bytes:
        cipher_enc.update(aad_bytes)
    ciphertext, tag = cipher_enc.encrypt_and_digest(plaintext_bytes)

    # Normal authenticated decryption
    cipher_dec = AES.new(key, AES.MODE_GCM, nonce=nonce)
    if aad_bytes:
        cipher_dec.update(aad_bytes)
    recovered_bytes = cipher_dec.decrypt_and_verify(ciphertext, tag)
    decrypted_text = recovered_bytes.decode("utf-8")

    # Tamper detection verification: flip 1 bit in the first ciphertext byte
    tamper_rejected = False
    if len(ciphertext) > 0:
        tampered_ct = bytes([ciphertext[0] ^ 0x01]) + ciphertext[1:]
        cipher_tamper = AES.new(key, AES.MODE_GCM, nonce=nonce)
        if aad_bytes:
            cipher_tamper.update(aad_bytes)
        try:
            cipher_tamper.decrypt_and_verify(tampered_ct, tag)
        except ValueError:
            tamper_rejected = True

    return AESDemoResult(
        key_bits=key_bits,
        key_hex=key.hex(),
        nonce_hex=nonce.hex(),
        aad_text=aad_text,
        plaintext=plaintext,
        ciphertext_b64=base64.b64encode(ciphertext).decode("ascii"),
        tag_hex=tag.hex(),
        decrypted_text=decrypted_text,
        verified_match=(decrypted_text == plaintext),
        tamper_rejected=tamper_rejected,
    )


def render_module() -> None:
    """Render Module 1: Classical Cryptography in Streamlit."""
    render_module_header(
        title="Module 1: Classical Cryptography (RSA & AES)",
        subtitle="Explore how modern asymmetric (RSA-OAEP) and symmetric (AES-GCM) cryptography protect data before quantum attacks enter the picture.",
        badge="CLASSICAL BASELINE • PYCRYPTODOME",
    )

    render_educational_sections(
        introduction=(
            "Modern secure communication combines two complementary families of cryptography: "
            "<strong>asymmetric (public-key) cryptography</strong> such as RSA for key exchange and signatures, "
            "and <strong>symmetric cryptography</strong> such as AES for high-speed bulk data encryption. "
            "Understanding their mechanics is essential before analyzing why quantum computers threaten RSA catastrophically while affecting AES far more modestly."
        ),
        simple_explanation=(
            "<strong>RSA (Asymmetric):</strong> Think of a padlock anyone can snap shut (<em>public key</em>), "
            "but only the owner has the physical key to open (<em>private key</em>).<br><br>"
            "<strong>AES (Symmetric):</strong> Both sender and receiver share the exact same secret key—"
            "much faster for encrypting large files, messages, and network traffic once the key is shared."
        ),
        technical_explanation=(
            "<strong>RSA-OAEP (PKCS#1 v2.2):</strong> Uses modular exponentiation over a composite modulus "
            "<code>N = p · q</code> of two large primes, wrapped in Optimal Asymmetric Encryption Padding (OAEP) with SHA-256 "
            "to prevent chosen-ciphertext and deterministic padding attacks. <em>Note: 1024-bit RSA is shown strictly for educational comparison; "
            "production systems require ≥2048-bit (and are migrating to PQC).</em><br><br>"
            "<strong>AES-GCM (NIST SP 800-38D):</strong> A 128-bit block cipher in Galois/Counter Mode using a unique 96-bit nonce, "
            "providing both confidentiality (CTR stream) and integrity/authenticity (GHASH 128-bit tag)."
        ),
    )

    st.markdown("---")
    tab_rsa, tab_aes = st.tabs(["Asymmetric: RSA-OAEP Demo", "Symmetric: AES-GCM Demo"])

    # ---------------- RSA TAB ----------------
    with tab_rsa:
        st.markdown("### 4. Input Section (RSA-OAEP)")
        col_in1, col_in2 = st.columns([2, 1])
        with col_in1:
            rsa_plaintext = st.text_area(
                "Plaintext message to encrypt with RSA-OAEP",
                value="QuantumShield: RSA relies on integer factorization!",
                height=100,
                key="rsa_plaintext_input",
            )
        with col_in2:
            rsa_bits = st.selectbox(
                "RSA Key Size (bits)",
                options=list(SUPPORTED_RSA_BITS),
                index=1,
                help="1024-bit is deprecated for real security and shown only as an educational reference. 2048-bit+ is the classical baseline.",
                key="rsa_key_bits_select",
            )
            if rsa_bits == 1024:
                st.warning("Educational Demo Only: 1024-bit RSA is classically weak and deprecated.")
            else:
                st.success(f"Production Baseline Size: {rsa_bits}-bit RSA (classically secure; quantum-vulnerable).")

        st.markdown("### 5. Execute RSA Encryption & Decryption")
        if st.button("Generate RSA Keys, Encrypt & Decrypt", type="primary", key="run_rsa_btn"):
            try:
                res = run_rsa_oaep_demo(rsa_plaintext, int(rsa_bits))
                st.session_state["rsa_last_result"] = res
            except ValueError as exc:
                st.error(f"Input validation error: {exc}")
            except Exception as exc:
                st.error(f"Unexpected cryptographic error: {exc}")

        rsa_res: RSADemoResult | None = st.session_state.get("rsa_last_result")
        if rsa_res is not None:
            st.markdown("### 6. Actual Output (RSA-OAEP)")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Modulus Size", f"{rsa_res.key_bits} bits")
            m2.metric("Public Exponent (e)", str(rsa_res.public_exponent))
            m3.metric("Max OAEP Payload", f"{rsa_res.max_plaintext_bytes} B")
            m4.metric("Round-Trip Integrity", "MATCH" if rsa_res.verified_match else "FAILED")

            with st.expander("Public & Private Key Details", expanded=True):
                st.markdown(f"**Modulus `N` preview:** `{rsa_res.modulus_hex_preview}`")
                col_k1, col_k2 = st.columns(2)
                with col_k1:
                    st.text_area("Public Key (PEM — Safe to Share)", rsa_res.public_pem, height=160, disabled=True)
                with col_k2:
                    st.text_area("Private Key (PEM — Kept Secret)", rsa_res.private_pem_preview, height=160, disabled=True)

            st.markdown("**Ciphertext (Base64):**")
            st.code(rsa_res.ciphertext_b64, language="text")
            st.markdown(f"**Recovered Plaintext:** `{rsa_res.decrypted_text}`")

            render_interpretation_and_math(
                interpretation=(
                    f"A fresh <strong>{rsa_res.key_bits}-bit</strong> RSA key pair was generated. "
                    "Notice that even if you click Execute twice with the exact same message, the ciphertext changes completely—"
                    "this is because <strong>OAEP</strong> injects fresh randomness before applying the RSA trapdoor permutation. "
                    "In production, RSA-2048 typically encrypts only a short symmetric session key (hybrid encryption), not large files."
                ),
                math_markdown=(
                    "RSA chooses two large primes $p, q$, sets $N = p \\cdot q$ and $\\varphi(N) = (p-1)(q-1)$, "
                    "picks $e$ coprime to $\\varphi(N)$ (commonly $65537$), and computes $d \\equiv e^{-1} \\pmod{\\varphi(N)}$. "
                    "Security rests on the classical hardness of factoring $N$ back into $p$ and $q$."
                ),
                math_latex=r"c \equiv m_{\text{OAEP}}^e \pmod{N}, \qquad m_{\text{OAEP}} \equiv c^d \pmod{N}",
            )

    # ---------------- AES TAB ----------------
    with tab_aes:
        st.markdown("### 4. Input Section (AES-GCM)")
        col_a1, col_a2 = st.columns([2, 1])
        with col_a1:
            aes_plaintext = st.text_area(
                "Plaintext message to encrypt with AES-GCM",
                value="Confidential payload: Symmetric keys resist Shor's algorithm!",
                height=100,
                key="aes_plaintext_input",
            )
            aes_aad = st.text_input(
                "Associated Authenticated Data (AAD — authenticated but not encrypted)",
                value="QuantumShield-Session-v1",
                key="aes_aad_input",
            )
        with col_a2:
            aes_bits = st.radio(
                "AES Key Strength",
                options=list(SUPPORTED_AES_BITS),
                index=1,
                format_func=lambda b: f"AES-{b} ({b}-bit key)",
                key="aes_bits_radio",
            )

        st.markdown("### 5. Execute AES-GCM Encryption & Verification")
        if st.button("Generate Key/Nonce, Encrypt & Verify AES-GCM", type="primary", key="run_aes_btn"):
            try:
                aes_res = run_aes_gcm_demo(aes_plaintext, int(aes_bits), aes_aad)  # type: ignore[arg-type]
                st.session_state["aes_last_result"] = aes_res
            except ValueError as exc:
                st.error(f"Input validation error: {exc}")
            except Exception as exc:
                st.error(f"Unexpected AES error: {exc}")

        aes_res: AESDemoResult | None = st.session_state.get("aes_last_result")
        if aes_res is not None:
            st.markdown("### 6. Actual Output (AES-GCM)")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Cipher Variant", f"AES-{aes_res.key_bits}-GCM")
            m2.metric("Nonce Length", "96 bits (12 B)")
            m3.metric("Round-Trip Match", "MATCH" if aes_res.verified_match else "FAILED")
            m4.metric("1-Bit Tamper Test", "REJECTED" if aes_res.tamper_rejected else "NOT TESTED")

            col_o1, col_o2 = st.columns(2)
            with col_o1:
                st.markdown("**Generated Secret Key (Hex):**")
                st.code(aes_res.key_hex, language="text")
                st.markdown("**Random 96-bit Nonce (Hex):**")
                st.code(aes_res.nonce_hex, language="text")
            with col_o2:
                st.markdown("**Ciphertext (Base64):**")
                st.code(aes_res.ciphertext_b64, language="text")
                st.markdown("**128-bit GCM Authentication Tag (Hex):**")
                st.code(aes_res.tag_hex, language="text")

            st.markdown(f"**Decrypted & Verified Plaintext:** `{aes_res.decrypted_text}`")

            render_interpretation_and_math(
                interpretation=(
                    f"AES-{aes_res.key_bits}-GCM encrypted the message using a randomly generated {aes_res.key_bits}-bit key and "
                    "96-bit nonce, and produced a 128-bit GMAC authentication tag. Our built-in 1-bit tamper check confirmed that modifying "
                    "even a single bit of ciphertext immediately triggers an authentication failure (<code>ValueError: MAC check failed</code>) before plaintext is released."
                ),
                math_markdown=(
                    "AES transforms 128-bit state blocks over 10 rounds (AES-128) or 14 rounds (AES-256) using "
                    "SubBytes ($\\mathrm{GF}(2^8)$ inversion), ShiftRows, MixColumns, and AddRoundKey. "
                    "GCM pairs CTR-mode encryption with universal hashing over $\\mathrm{GF}(2^{128})$."
                ),
                math_latex=r"C_i = P_i \oplus E_K(\mathrm{ctr}_i), \qquad T = \mathrm{GHASH}_H(A, C) \oplus E_K(J_0)",
            )
