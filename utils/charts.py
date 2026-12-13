"""Reusable dark-navy Plotly visualizations for QuantumShield."""

from __future__ import annotations

from typing import Dict, Iterable, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

BG_COLOR = "#0B1220"
CARD_BG = "#111A2E"
GRID_COLOR = "#1E2D4A"
TEXT_COLOR = "#E2E8F0"
MUTED_TEXT = "#94A3B8"
CYAN = "#00E5FF"
BLUE = "#38BDF8"
GREEN = "#10B981"
AMBER = "#F59E0B"
RED = "#EF4444"
PURPLE = "#A78BFA"


def apply_dark_navy_layout(fig: go.Figure, title: str, height: int = 420) -> go.Figure:
    """Apply consistent dark-navy cybersecurity styling to any Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color=TEXT_COLOR)),
        paper_bgcolor=CARD_BG,
        plot_bgcolor=BG_COLOR,
        font=dict(color=TEXT_COLOR, family="Inter, Segoe UI, sans-serif"),
        height=height,
        margin=dict(l=55, r=25, t=55, b=55),
        legend=dict(
            bgcolor="rgba(17,26,46,0.8)",
            bordercolor=GRID_COLOR,
            borderwidth=1,
            font=dict(color=TEXT_COLOR),
        ),
        xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
        yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR),
    )
    return fig


def plot_measurement_histogram(
    counts: Dict[str, int],
    title: str,
    highlight_states: Optional[Iterable[str]] = None,
    x_label: str = "Measured Bitstring",
) -> go.Figure:
    """Render a Plotly measurement probability histogram from Qiskit Aer counts."""
    total_shots = max(sum(counts.values()), 1)
    sorted_items = sorted(counts.items(), key=lambda kv: kv[0])
    highlight_set = set(highlight_states or [])

    states = [k for k, _ in sorted_items]
    shots = [v for _, v in sorted_items]
    probs = [v / total_shots for v in shots]
    colors = [CYAN if s in highlight_set else "#334E7B" for s in states]

    fig = go.Figure(
        data=[
            go.Bar(
                x=states,
                y=probs,
                text=[f"{p * 100:.1f}% ({c})" for p, c in zip(probs, shots)],
                textposition="auto",
                marker=dict(color=colors, line=dict(color=BLUE, width=1)),
                hovertemplate=(
                    "State: <b>%{x}</b><br>"
                    "Probability: %{y:.4f}<br>"
                    "Counts: %{text}<extra></extra>"
                ),
            )
        ]
    )
    apply_dark_navy_layout(fig, title=title, height=390)
    fig.update_xaxes(title_text=x_label, type="category")
    fig.update_yaxes(title_text="Measured Probability", range=[0, min(1.08, max(probs) * 1.25 + 0.05)])
    return fig


def plot_grover_query_scaling() -> go.Figure:
    """Compare classical O(2^k) vs Grover O(2^(k/2)) query counts for 4-bit to 256-bit keys."""
    key_bits = [4, 8, 16, 32, 64, 128, 192, 256]
    # Use log2 values so 2^256 never overflows float64 precision in axis display
    classical_log2 = [float(k) for k in key_bits]
    grover_log2 = [k / 2.0 for k in key_bits]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=key_bits,
            y=classical_log2,
            mode="lines+markers",
            name="Classical Brute Force: log₂(2^k) = k",
            line=dict(color=GREEN, width=3),
            marker=dict(size=8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=key_bits,
            y=grover_log2,
            mode="lines+markers",
            name="Grover Query Bound: log₂(2^(k/2)) = k/2",
            line=dict(color=AMBER, width=3, dash="dash"),
            marker=dict(size=8),
        )
    )
    fig.add_hline(
        y=128,
        line_dash="dot",
        line_color=CYAN,
        annotation_text="128-bit Post-Quantum Security Threshold (AES-256 meets this)",
        annotation_position="top left",
        annotation_font_color=CYAN,
    )
    apply_dark_navy_layout(fig, title="Symmetric Key Search Complexity: Classical vs. Ideal Grover", height=400)
    fig.update_xaxes(title_text="Key Length k (bits)", tickvals=key_bits)
    fig.update_yaxes(title_text="Search Operations (log₂ scale)")
    return fig


def plot_resource_metric_comparison(
    df: pd.DataFrame,
    metric_col: str,
    title: str,
    y_axis_title: str,
    log_y: bool = True,
) -> go.Figure:
    """Plot a literature resource metric (logical qubits, physical qubits, or gate count)."""
    filtered = df.dropna(subset=[metric_col]).copy()
    if filtered.empty:
        fig = go.Figure()
        apply_dark_navy_layout(fig, title=f"{title} (No reported numeric values)", height=360)
        return fig

    filtered["label"] = filtered["target_cipher"] + " — " + filtered["short_citation"]
    color_map = {
        "RSA-2048": RED,
        "AES-128": AMBER,
        "AES-192": BLUE,
        "AES-256": GREEN,
    }

    fig = px.bar(
        filtered,
        x="label",
        y=metric_col,
        color="target_cipher",
        color_discrete_map=color_map,
        hover_data={
            "short_citation": True,
            "quantum_algorithm": True,
            "estimated_runtime": True,
            "qubit_scope": True,
            "hardware_assumptions": True,
            "label": False,
        },
        text_auto=".2s",
    )
    apply_dark_navy_layout(fig, title=title, height=440)
    fig.update_xaxes(title_text="Cipher & Literature Source", tickangle=-22)
    fig.update_yaxes(title_text=y_axis_title, type="log" if log_y else "linear")
    return fig


def plot_classical_vs_quantum_bits(df_summary: pd.DataFrame) -> go.Figure:
    """Compare classical vs quantum attack complexity (log2 operations) across ciphers."""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Classical Attack Complexity (log₂ ops)",
            x=df_summary["Cipher"],
            y=df_summary["Classical_Log2_Ops"],
            marker_color=GREEN,
            text=[f"~2^{v:.0f}" for v in df_summary["Classical_Log2_Ops"]],
            textposition="outside",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Quantum Attack Complexity (log₂ ops)",
            x=df_summary["Cipher"],
            y=df_summary["Quantum_Log2_Ops"],
            marker_color=RED,
            text=[f"~2^{v:.0f}" for v in df_summary["Quantum_Log2_Ops"]],
            textposition="outside",
        )
    )
    apply_dark_navy_layout(
        fig,
        title="Classical vs. Quantum Attack Complexity (log₂ Operations — Lower = Easier to Break)",
        height=430,
    )
    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="Cryptographic Primitive")
    fig.update_yaxes(title_text="Attack Cost (log₂ operations)", range=[0, 300])
    return fig


def plot_space_time_tradeoff(df: pd.DataFrame) -> go.Figure:
    """Scatter plot comparing Logical Qubits vs Gate Count across published papers."""
    filtered = df.dropna(subset=["logical_qubits", "gate_count_numeric"]).copy()
    color_map = {
        "RSA-2048": RED,
        "AES-128": AMBER,
        "AES-192": BLUE,
        "AES-256": GREEN,
    }
    fig = px.scatter(
        filtered,
        x="logical_qubits",
        y="gate_count_numeric",
        color="target_cipher",
        symbol="quantum_algorithm",
        size="bubble_size",
        size_max=28,
        color_discrete_map=color_map,
        hover_name="short_citation",
        hover_data={
            "physical_qubits": True,
            "estimated_runtime": True,
            "hardware_assumptions": True,
            "bubble_size": False,
        },
    )
    apply_dark_navy_layout(
        fig,
        title="Resource Landscape: Logical Qubits vs. Quantum Gate / T-Gate Cost (Log-Log)",
        height=440,
    )
    fig.update_xaxes(title_text="Logical Qubits (log scale)", type="log")
    fig.update_yaxes(title_text="Gate / Toffoli / T-Gate Count (log scale)", type="log")
    return fig
