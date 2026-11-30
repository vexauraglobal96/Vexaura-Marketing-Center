import json

from ai.gemini_engine import generate_text
from ai.task_assistant import collect_signals

REPORT_SYSTEM_PROMPT = (
    "You are a senior marketing analyst writing a report for a business owner "
    "in clear, professional English. Use ONLY the data provided. The data is "
    "simulated demo data, so never claim it is real, and never mention "
    "metrics, tools or people that were not provided. Always refer to the "
    "actual numbers."
)

NARRATIVE_SECTIONS = [
    "Executive Summary",
    "Weak Areas",
    "Performance Improvements",
    "Recommendations",
    "Next Steps",
]


def _parse_sections(text):
    names = {name.lower(): name for name in NARRATIVE_SECTIONS}
    sections = {}
    current = None
    for line in text.splitlines():
        cleaned = line.strip().lstrip("#").strip().strip("*").strip()
        cleaned = cleaned.lstrip("0123456789. ").strip().rstrip(":").strip("*").strip()
        key = cleaned.lower()
        if key in names and (line.strip().startswith("#") or line.strip().startswith("*") or line.strip()[:1].isdigit()):
            current = names[key]
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return {name: "\n".join(lines).strip() for name, lines in sections.items() if "".join(lines).strip()}


def write_narrative(report):
    """Returns (sections_dict, error). One of them is always None."""
    payload = {
        "report_type": report["type"],
        "date": report["date"],
        "kpis": [{"metric": k, "value": v, "change": c} for k, v, c in report["kpis"]],
        "completed_tasks": report["completed"],
        "pending_tasks": report["pending"],
        "dashboard_signals": collect_signals(),
    }
    prompt = (
        f"Write the narrative parts of a {report['type']} dated {report['date']}.\n\n"
        f"Report data (simulated demo data):\n{json.dumps(payload, indent=2)}\n\n"
        "Write exactly these five sections, each starting with a markdown heading "
        "in this exact form:\n"
        "## Executive Summary\n## Weak Areas\n## Performance Improvements\n"
        "## Recommendations\n## Next Steps\n\n"
        "Rules: the Executive Summary is 3 to 4 sentences. The other sections use "
        "2 to 4 bullet points each. Focus on this report type and use only the "
        "dashboard signals that are relevant to it. Keep the whole answer under "
        "350 words."
    )
    text, error = generate_text(prompt, REPORT_SYSTEM_PROMPT)
    if error:
        return None, error
    sections = _parse_sections(text)
    if "Executive Summary" not in sections:
        return None, "The AI response could not be read as a report. Please try again."
    return sections, None


def fallback_narrative(report_type):
    return {
        "Executive Summary": (
            f"This {report_type} summarizes the latest simulated performance data. "
            "Overall activity is healthy, with a few areas that need attention. "
            "(Demo text shown because the live AI is unavailable.)"
        ),
        "Weak Areas": (
            "- Some metrics declined compared with the previous period.\n"
            "- A few tasks are overdue and need attention."
        ),
        "Performance Improvements": (
            "- Several channels grew compared with the previous period.\n"
            "- Completed tasks helped move key projects forward."
        ),
        "Recommendations": (
            "- Focus first on the weakest metrics in this report.\n"
            "- Repeat the content and campaigns that performed best."
        ),
        "Next Steps": (
            "- Finish the overdue tasks.\n"
            "- Review the results again next period."
        ),
    }