"""Primary academic and standards references used across QuantumShield."""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Reference:
    key: str
    category: str
    title: str
    authors_or_org: str
    year: int
    venue: str
    url: str
    summary: str


REFERENCES: List[Reference] = [
    Reference(
        key="gidney_ekera_2021",
        category="RSA / Shor Resource Estimation",
        title="How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits",
        authors_or_org="Craig Gidney, Martin Ekerå",
        year=2021,
        venue="Quantum 5, 433 (arXiv:1905.09749)",
        url="https://quantum-journal.org/papers/q-2021-04-15-433/",
        summary=(
            "Baseline fault-tolerant surface-code estimate for factoring RSA-2048 using "
            "windowed arithmetic and Ekerå-Håstad short discrete logarithms."
        ),
    ),
    Reference(
        key="gouzien_sangouard_2021",
        category="RSA / Shor Resource Estimation",
        title="Factoring 2048-bit RSA Integers in 177 Days with 13436 Qubits and a Multimode Memory",
        authors_or_org="Élie Gouzien, Nicolas Sangouard",
        year=2021,
        venue="Physical Review Letters 127, 140503 (arXiv:2103.06159)",
        url="https://arxiv.org/abs/2103.06159",
        summary=(
            "Demonstrates a space-time trade-off pairing a 13,436-physical-qubit processor "
            "with a rare-earth multimode quantum memory and 3D gauge color codes."
        ),
    ),
    Reference(
        key="gidney_2025",
        category="RSA / Shor Resource Estimation",
        title="How to factor 2048 bit RSA integers with less than a million noisy qubits",
        authors_or_org="Craig Gidney",
        year=2025,
        venue="arXiv:2505.15917",
        url="https://arxiv.org/abs/2505.15917",
        summary=(
            "Updates Gidney & Ekerå (2021) using approximate residue arithmetic, yoked surface "
            "codes, and magic state cultivation, reducing physical qubits below 1M with <1 week runtime."
        ),
    ),
    Reference(
        key="grassl_2016",
        category="AES / Grover Resource Estimation",
        title="Applying Grover's Algorithm to AES: Quantum Resource Estimates",
        authors_or_org="Markus Grassl, Brandon Langenberg, Martin Roetteler, Rainer Steinwandt",
        year=2016,
        venue="PQCrypto 2016 / LNCS 9606 (arXiv:1512.04965)",
        url="https://arxiv.org/abs/1512.04965",
        summary=(
            "First full Clifford+T reversible circuit synthesis for AES-128, AES-192, and AES-256 "
            "Grover oracles, prioritizing minimal logical qubit width."
        ),
    ),
    Reference(
        key="jaques_2020",
        category="AES / Grover Resource Estimation",
        title="Implementing Grover Oracles for Quantum Key Search on AES and LowMC",
        authors_or_org="Samuel Jaques, Michael Naehrig, Martin Roetteler, Fernando Virdia",
        year=2020,
        venue="EUROCRYPT 2020 (arXiv:1910.01700)",
        url="https://arxiv.org/abs/1910.01700",
        summary=(
            "Q#-verified AES Grover oracle cost models minimizing T-depth and depth-times-width "
            "for NIST PQC security level calibration."
        ),
    ),
    Reference(
        key="nist_pqc_criteria",
        category="NIST Security Categories",
        title="Submission Requirements and Evaluation Criteria for the Post-Quantum Cryptography Standardization Process",
        authors_or_org="National Institute of Standards and Technology (NIST)",
        year=2016,
        venue="NIST PQC Call for Proposals (MAXDEPTH Security Categories 1, 3, 5)",
        url="https://csrc.nist.gov/projects/post-quantum-cryptography",
        summary=(
            "Defines quantum attack gate bounds under sequential circuit depth limits "
            "(MAXDEPTH = 2^40, 2^64, 2^96) benchmarked against AES-128, AES-192, and AES-256."
        ),
    ),
    Reference(
        key="nist_fips_203",
        category="Post-Quantum Standards",
        title="FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM)",
        authors_or_org="National Institute of Standards and Technology (NIST)",
        year=2024,
        venue="NIST Federal Information Processing Standard 203",
        url="https://csrc.nist.gov/pubs/fips/203/final",
        summary="Standardizes ML-KEM (derived from CRYSTALS-Kyber) for quantum-resistant key establishment.",
    ),
    Reference(
        key="nist_fips_204",
        category="Post-Quantum Standards",
        title="FIPS 204: Module-Lattice-Based Digital Signature Standard (ML-DSA)",
        authors_or_org="National Institute of Standards and Technology (NIST)",
        year=2024,
        venue="NIST Federal Information Processing Standard 204",
        url="https://csrc.nist.gov/pubs/fips/204/final",
        summary="Standardizes ML-DSA (derived from CRYSTALS-Dilithium) as the primary PQC digital signature standard.",
    ),
    Reference(
        key="nist_fips_205",
        category="Post-Quantum Standards",
        title="FIPS 205: Stateless Hash-Based Digital Signature Standard (SLH-DSA)",
        authors_or_org="National Institute of Standards and Technology (NIST)",
        year=2024,
        venue="NIST Federal Information Processing Standard 205",
        url="https://csrc.nist.gov/pubs/fips/205/final",
        summary="Standardizes SLH-DSA (derived from SPHINCS+) as a conservative hash-based signature backup.",
    ),
    Reference(
        key="shor_1997",
        category="Foundational Quantum Algorithms",
        title="Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer",
        authors_or_org="Peter W. Shor",
        year=1997,
        venue="SIAM Journal on Computing 26(5), 1484-1509",
        url="https://arxiv.org/abs/quant-ph/9508027",
        summary="Introduces the quantum period-finding algorithm that breaks integer factorization and discrete log in polynomial time.",
    ),
    Reference(
        key="grover_1996",
        category="Foundational Quantum Algorithms",
        title="A Fast Quantum Mechanical Algorithm for Database Search",
        authors_or_org="Lov K. Grover",
        year=1996,
        venue="STOC 1996",
        url="https://arxiv.org/abs/quant-ph/9605043",
        summary="Establishes O(sqrt(N)) quantum query complexity for unstructured search via amplitude amplification.",
    ),
    Reference(
        key="qiskit_docs",
        category="Quantum Simulation Tooling",
        title="Qiskit & Qiskit Aer Documentation",
        authors_or_org="IBM Quantum / Qiskit Contributors",
        year=2024,
        venue="IBM Quantum Documentation",
        url="https://docs.quantum.ibm.com/",
        summary="Open-source SDK and high-performance quantum circuit simulator (AerSimulator) used in QuantumShield.",
    ),
]


def get_references_by_category(category: str | None = None) -> List[Reference]:
    """Return all references, or filter by exact category name."""
    if not category:
        return list(REFERENCES)
    return [ref for ref in REFERENCES if ref.category == category]
