"""Reusable educational layout components for QuantumShield modules."""

import streamlit as st


def render_module_header(title: str, subtitle: str, badge: str) -> None:
    """Render a consistent module banner with a cybersecurity badge."""
    st.markdown(
        f"""
        <div class="qs-hero">
            <span class="qs-badge">{badge}</span>
            <h1 class="qs-hero-title">{title}</h1>
            <p class="qs-hero-sub">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_educational_sections(
    introduction: str,
    simple_explanation: str,
    technical_explanation: str,
) -> None:
    """Render Introduction, Simple Explanation, and Technical Explanation blocks."""
    st.markdown("### 1. Introduction")
    st.markdown(f'<div class="qs-card">{introduction}</div>', unsafe_allow_html=True)

    col_simple, col_tech = st.columns(2, gap="medium")
    with col_simple:
        st.markdown("### 2. Simple Explanation")
        st.info(simple_explanation)
    with col_tech:
        st.markdown("### 3. Technical Explanation")
        st.markdown(f'<div class="qs-card">{technical_explanation}</div>', unsafe_allow_html=True)


def render_interpretation_and_math(
    interpretation: str,
    math_markdown: str,
    math_latex: str | None = None,
) -> None:
    """Render Interpretation of Output and Mathematical Explanation blocks."""
    st.markdown("### 7. Interpretation of Output")
    st.markdown(f'<div class="qs-card qs-card-accent">{interpretation}</div>', unsafe_allow_html=True)

    st.markdown("### 8. Mathematical Explanation")
    st.markdown(math_markdown)
    if math_latex:
        st.latex(math_latex)
