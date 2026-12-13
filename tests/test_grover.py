"""Automated tests for Module 3: Grover's Algorithm."""

import pytest

from modules.aes_grover import (
    optimal_grover_iterations,
    run_grover_simulation,
    theoretical_grover_probability,
)


def test_optimal_grover_iterations():
    assert optimal_grover_iterations(2) == 1
    assert optimal_grover_iterations(3) == 2
    assert optimal_grover_iterations(4) == 3


@pytest.mark.parametrize("target", ["00", "10", "101", "0110"])
def test_grover_aer_finds_marked_state(target):
    result = run_grover_simulation(target_bitstring=target, shots=1024, seed=123)
    assert result.most_probable_state == target
    assert result.target_probability > 0.85
    assert result.theoretical_success_prob > 0.90


def test_grover_rejects_invalid_bitstring():
    with pytest.raises(ValueError):
        run_grover_simulation(target_bitstring="102", shots=512)
    with pytest.raises(ValueError):
        run_grover_simulation(target_bitstring="1", shots=512)
