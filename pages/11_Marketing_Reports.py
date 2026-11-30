import pandas as pd
import streamlit as st

from ai.report_writer import fallback_narrative, write_narrative
from utils.report_generator import REPORT_TYPES, build_report, to_csv

st.markdown('<h1 class="hero-title">Marketing Reports</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Generate a professional report in one click. '
    "Numbers come from your dashboard data and the AI writes the analysis.</p>",
    unsafe_allow_html=True,
)

report_type = st.selectbox("Report type", REPORT_TYPES, key="report_type")

if st.button("Generate report", key="report_btn"):
    report = build_report(report_type)
    with st.spinner("Writing your report..."):
        sections, error = write_narrative(report)
    if error:
        sections = fallback_narrative(report["type"])
    st.session_state["report_result"] = {
        "report": report,
        "sections": sections,
        "error": error,
    }

if "report_result" in st.session_state:
    result = st.session_state["report_result"]
    report = result["report"]
    sections = result["sections"]

    def text_of(name):
        return sections.get(name, "Not provided.")

    def bullets(items, empty_text):
        if not items:
            return empty_text
        return "\n".join(f"- {item}" for item in items)

    st.write("")
    with st.container(border=True):
        st.markdown(f'<div class="card-title">{report["type"]}</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="card-sub">Generated on {report["date"]} · Simulated demo data</div>',
            unsafe_allow_html=True,
        )

        if result["error"]:
            st.warning(
                "Live AI is unavailable right now, so demo text is used for the written sections."
            )
            st.caption(result["error"])

        st.markdown("#### 1. Executive Summary")
        st.markdown(text_of("Executive Summary"))

        st.markdown("#### 2. Key Performance Indicators")
        kpi_table = pd.DataFrame(report["kpis"], columns=["Metric", "Value", "Change"])
        st.dataframe(kpi_table, hide_index=True, width="stretch")

        st.markdown("#### 3. Work Completed")
        st.markdown(bullets(report["completed"], "No completed tasks in this area."))

        st.markdown("#### 4. Pending Activities")
        st.markdown(bullets(report["pending"], "No pending tasks in this area."))

        st.markdown("#### 5. Weak Areas")
        st.markdown(text_of("Weak Areas"))

        st.markdown("#### 6. Performance Improvements")
        st.markdown(text_of("Performance Improvements"))

        st.markdown("#### 7. Recommendations")
        st.markdown(text_of("Recommendations"))

        st.markdown("#### 8. Next Steps")
        st.markdown(text_of("Next Steps"))

    st.write("")
    file_name = report["type"].lower().replace(" ", "_") + ".csv"
    st.download_button(
        "Download as CSV",
        data=to_csv(report, sections),
        file_name=file_name,
        mime="text/csv",
        key="report_csv",
    )