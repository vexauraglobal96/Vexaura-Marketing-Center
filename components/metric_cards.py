import streamlit as st


def kpi_card(label, value, delta, positive=True):
    color = "#34D399" if positive else "#F43F5E"
    arrow = "▲" if positive else "▼"
    html = (
        '<div class="kpi-card">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-delta" style="color:{color}">{arrow} {delta}'
        '<span>vs previous period</span></div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)