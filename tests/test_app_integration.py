"""End-to-end Streamlit AppTest verification across all QuantumShield pages."""

from pathlib import Path
from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_app_navigation_and_module_executions():
    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception

    # 1. Module 1: Classical Crypto (RSA & AES)
    at.sidebar.radio(key="sidebar_navigation").set_value("Module 1: Classical Crypto (RSA & AES)").run()
    assert not at.exception
    at.button(key="run_rsa_btn").click().run()
    assert not at.exception
    at.button(key="run_aes_btn").click().run()
    assert not at.exception

    # 2. Module 2: Shor's Algorithm
    at.sidebar.radio(key="sidebar_navigation").set_value("Module 2: Shor's Algorithm (RSA)").run()
    assert not at.exception
    at.button(key="run_shor_btn").click().run()
    assert not at.exception

    # 3. Module 3: Grover's Algorithm
    at.sidebar.radio(key="sidebar_navigation").set_value("Module 3: Grover's Algorithm (AES)").run()
    assert not at.exception
    at.button(key="run_grover_btn").click().run()
    assert not at.exception

    # 4. Module 4: Resource Estimation
    at.sidebar.radio(key="sidebar_navigation").set_value("Module 4: Resource Estimation").run()
    assert not at.exception
    at.button(key="run_resources_btn").click().run()
    assert not at.exception

    # 5. Module 5: PQC & Migration Checklist
    at.sidebar.radio(key="sidebar_navigation").set_value("Module 5: PQC & Migration Checklist").run()
    assert not at.exception
    at.button(key="pqc_select_all").click().run()
    assert not at.exception
    at.button(key="run_pqc_btn").click().run()
    assert not at.exception

    # 6. References page
    at.sidebar.radio(key="sidebar_navigation").set_value("References & Citations").run()
    assert not at.exception
