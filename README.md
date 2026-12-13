# QuantumShield – Quantum Cryptography Risk Analyzer

**Research Title:** *"When Will RSA and AES Break? A Reproducible Resource-Estimation Study and a Post-Quantum Migration Checklist"*

An educational and research-oriented Quantum Computing web application built with **Python, Qiskit, Qiskit Aer, Streamlit, Plotly, Pandas, and PyCryptodome**. QuantumShield demonstrates classical cryptography, genuine quantum circuit simulations of Shor's and Grover's algorithms, peer-reviewed quantum resource estimation, and an actionable Post-Quantum Cryptography (PQC) migration checklist.

---

## Project Architecture

```text
quantumshield/
├── app.py                        # Main Streamlit dashboard, dark-navy theme, & sidebar navigation
├── requirements.txt              # Python package dependencies
├── README.md                     # Documentation, setup, & references
├── .streamlit/
│   └── config.toml               # Dark-navy Streamlit theme configuration
├── modules/
│   ├── classical_crypto.py       # Module 1: RSA-OAEP (SHA-256) & AES-128/256-GCM
│   ├── rsa_shor.py               # Module 2: Qiskit Shor period-finding (N=15) + RSA-2048 estimates
│   ├── aes_grover.py             # Module 3: Qiskit Grover search (2–5 qubits) + AES scaling
│   ├── resource_estimation.py    # Module 4: Literature comparison & log-scale Plotly dashboard
│   └── pqc_migration.py          # Module 5: NIST FIPS 203/204/205 & interactive checklist
├── utils/
│   ├── charts.py                 # Reusable dark-navy Plotly visualizations
│   ├── explanations.py           # Structured educational UI blocks (8-step flow)
│   └── references.py             # Primary academic & NIST citation registry
├── data/
│   ├── rsa_estimates.csv         # Peer-reviewed / preprint RSA-2048 resource estimates
│   └── aes_estimates.csv         # Peer-reviewed AES-128/192/256 Grover resource estimates
└── tests/
    ├── test_classical_crypto.py  # Unit tests for RSA-OAEP & AES-GCM
    ├── test_grover.py            # Unit tests for Grover Qiskit Aer simulation
    ├── test_resources.py         # Unit tests for Shor N=15, CSV provenance, & PQC checklist
    └── test_app_integration.py   # End-to-end Streamlit AppTest UI & button verification
```

---

## Five Major Modules

1. **Module 1 – Classical Cryptography (`modules/classical_crypto.py`)**
   - **RSA-OAEP (SHA-256):** Key pair generation (1024-bit educational vs. 2048/3072-bit production sizes), payload bounds validation, OAEP encryption, and verified decryption.
   - **AES-128 & AES-256 (GCM):** Cryptographically random keys and 96-bit nonces, authenticated encryption with AAD, decryption verification, and a 1-bit ciphertext tamper test demonstrating GMAC tag rejection.

2. **Module 2 – RSA Quantum Attack: Shor's Algorithm (`modules/rsa_shor.py`)**
   - **Live Qiskit Aer Simulation (`N = 15`):** Controlled modular multiplication gates ($y \mapsto a^{2^j} y \bmod 15$) across coprime bases $a \in \{2, 4, 7, 8, 11, 13\}$, inverse Quantum Fourier Transform (`QFT†`), measurement histogram, circuit diagram, continued-fraction period recovery, and $\gcd$ factor extraction ($3 \times 5$).
   - **Scientific Integrity:** Explicitly distinguishes the 4-bit `N = 15` simulator demonstration from RSA-2048, which requires fault-tolerant quantum error correction analyzed in the literature comparison table.

3. **Module 3 – AES Quantum Attack: Grover's Algorithm (`modules/aes_grover.py`)**
   - **Live Qiskit Aer Simulation (`2–5` qubits):** Phase-flip oracle + Grover diffusion operator, customizable target bitstring and iteration count (including over-rotation observation), measurement histogram, and analytical $\sin^2((2k+1)\theta)$ comparison.
   - **AES-128 / 192 / 256 Analysis:** Compares classical $O(2^k)$ brute force with idealized $O(2^{k/2})$ Grover queries and explains why S-box T-depth, QEC overhead, and NIST `MAXDEPTH` constraints keep AES-256 practically secure.

4. **Module 4 – Quantum Resource Estimation & Comparison (`modules/resource_estimation.py`)**
   - Compares **RSA-2048**, **AES-128**, **AES-192**, and **AES-256** using verified primary-source CSV datasets (`data/rsa_estimates.csv`, `data/aes_estimates.csv`).
   - Strictly separates **logical qubits** from **physical noisy qubits**, separates **single-oracle** counts from **full-attack** totals, leaves unreported values blank rather than inventing data, and renders interactive log-scale Plotly comparisons.

5. **Module 5 – Post-Quantum Cryptography & Migration Checklist (`modules/pqc_migration.py`)**
   - Covers **NIST FIPS 203 (ML-KEM)**, **FIPS 204 (ML-DSA)**, and **FIPS 205 (SLH-DSA)**, Harvest-Now-Decrypt-Later (HNDL) threats, Cryptographic Bill of Materials (CBOM) discovery, hybrid transition paths, and why AES-256 scales rather than being replaced.
   - Includes a stateful 11-point PQC migration checklist with phase-by-phase tracking and completion progress.

---

## Installation & Running Instructions

### 1. Prerequisites
* **Python 3.12** (or Python 3.10–3.12)

### 2. Setup Virtual Environment & Dependencies (Windows PowerShell)
```powershell
cd "C:\Users\Naveen Kumar R\.gemini\antigravity\scratch\quantumshield"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Launch the Streamlit Application
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
Then open the local URL printed by Streamlit (typically `http://localhost:8501`) in your browser.

### 4. Run Automated Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

---

## Primary Research & Standards References

1. **Gidney, C., & Ekerå, M. (2021).** *How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits.* Quantum, 5, 433. https://quantum-journal.org/papers/q-2021-04-15-433/
2. **Gouzien, É., & Sangouard, N. (2021).** *Factoring 2048-bit RSA Integers in 177 Days with 13436 Qubits and a Multimode Memory.* Physical Review Letters, 127, 140503. https://arxiv.org/abs/2103.06159
3. **Gidney, C. (2025).** *How to factor 2048 bit RSA integers with less than a million noisy qubits.* arXiv:2505.15917. https://arxiv.org/abs/2505.15917
4. **Grassl, M., Langenberg, B., Roetteler, M., & Steinwandt, R. (2016).** *Applying Grover's Algorithm to AES: Quantum Resource Estimates.* PQCrypto 2016 (arXiv:1512.04965). https://arxiv.org/abs/1512.04965
5. **Jaques, S., Naehrig, M., Roetteler, M., & Virdia, F. (2020).** *Implementing Grover Oracles for Quantum Key Search on AES and LowMC.* EUROCRYPT 2020 (arXiv:1910.01700). https://arxiv.org/abs/1910.01700
6. **NIST (2016).** *Submission Requirements and Evaluation Criteria for the Post-Quantum Cryptography Standardization Process (MAXDEPTH Categories).* https://csrc.nist.gov/projects/post-quantum-cryptography
7. **NIST FIPS 203 (2024).** *Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM).* https://csrc.nist.gov/pubs/fips/203/final
8. **NIST FIPS 204 (2024).** *Module-Lattice-Based Digital Signature Standard (ML-DSA).* https://csrc.nist.gov/pubs/fips/204/final
9. **NIST FIPS 205 (2024).** *Stateless Hash-Based Digital Signature Standard (SLH-DSA).* https://csrc.nist.gov/pubs/fips/205/final
10. **Shor, P. W. (1997).** *Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer.* SIAM J. Comput. 26(5). https://arxiv.org/abs/quant-ph/9508027
11. **Grover, L. K. (1996).** *A Fast Quantum Mechanical Algorithm for Database Search.* STOC 1996. https://arxiv.org/abs/quant-ph/9605043
12. **IBM Quantum / Qiskit & Qiskit Aer Documentation.** https://docs.quantum.ibm.com/
