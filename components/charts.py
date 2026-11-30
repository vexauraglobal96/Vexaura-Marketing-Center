import plotly.graph_objects as go

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def traffic_bar_chart():
    values = [85, 110, 95, 130, 120, 190, 105, 115, 100, 125, 110, 140]
    colors = ["rgba(108, 99, 255, 0.28)"] * 12
    colors[5] = "#7C83FF"

    fig = go.Figure(
        go.Bar(
            x=MONTHS,
            y=values,
            marker_color=colors,
            marker_line_width=0,
            hovertemplate="%{x}: %{y}K visitors<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        bargap=0.35,
    )
    return fig


def budget_donut_chart():
    labels = ["Meta Ads", "Google Ads", "Content", "SEO", "Tools"]
    values = [400, 180, 120, 100, 60]
    colors = ["#6C63FF", "#A855F7", "#22D3EE", "#F59E0B", "#F43F5E"]

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.72,
            marker=dict(colors=colors, line=dict(color="#07071A", width=3)),
            textinfo="none",
            hovertemplate="%{label}: $%{value}K<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        legend=dict(font=dict(color="#C9CCE8")),
        annotations=[
            dict(
                text="<b>$860K</b>",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(size=26, color="#F1F2FF"),
            )
        ],
    )
    return fig




PLATFORM_COLORS = {
    "Instagram": "#E1306C",
    "Facebook": "#4C8DF6",
    "LinkedIn": "#22D3EE",
    "TikTok": "#A855F7",
    "YouTube": "#F43F5E",
}


def followers_line_chart(months, values):
    fig = go.Figure(
        go.Scatter(
            x=months,
            y=values,
            mode="lines+markers",
            line=dict(color="#8B8DFF", width=3, shape="spline"),
            marker=dict(size=7, color="#22D3EE"),
            fill="tozeroy",
            fillcolor="rgba(108, 99, 255, 0.12)",
            hovertemplate="%{x}: %{y:,} followers<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        xaxis=dict(showgrid=False),
        yaxis=dict(
            gridcolor="rgba(255,255,255,0.05)",
            range=[min(values) * 0.95, max(values) * 1.03],
        ),
    )
    return fig


def audience_donut(labels, values):
    colors = ["#6C63FF", "#A855F7", "#22D3EE", "#F59E0B", "#F43F5E"]
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.65,
            marker=dict(colors=colors, line=dict(color="#07071A", width=3)),
            textinfo="none",
            hovertemplate="%{label}: %{value}%<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        legend=dict(font=dict(color="#C9CCE8")),
    )
    return fig


def platform_comparison_chart(names, values, label):
    colors = [PLATFORM_COLORS.get(n, "#6C63FF") for n in names]
    fig = go.Figure(
        go.Bar(
            x=names,
            y=values,
            marker_color=colors,
            marker_line_width=0,
            hovertemplate="%{x}: %{y:,}<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)", title=label),
        bargap=0.45,
    )
    return fig



def traffic_trend_chart(labels, visitors, sessions):
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=sessions,
            name="Sessions",
            mode="lines",
            line=dict(color="#22D3EE", width=2, shape="spline"),
            hovertemplate="%{x}: %{y:,} sessions<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=visitors,
            name="Visitors",
            mode="lines+markers",
            line=dict(color="#8B8DFF", width=3, shape="spline"),
            marker=dict(size=6, color="#8B8DFF"),
            fill="tozeroy",
            fillcolor="rgba(108, 99, 255, 0.12)",
            hovertemplate="%{x}: %{y:,} visitors<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        legend=dict(orientation="h", y=1.12, font=dict(color="#C9CCE8")),
    )
    return fig


def horizontal_bar_chart(labels, values):
    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker_color="#6C63FF",
            marker_line_width=0,
            hovertemplate="%{y}: %{x:,} visitors<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(autorange="reversed"),
        bargap=0.4,
    )
    return fig



def simple_line_chart(labels, values, name="Value"):
    fig = go.Figure(
        go.Scatter(
            x=labels,
            y=values,
            name=name,
            mode="lines+markers",
            line=dict(color="#22D3EE", width=3, shape="spline"),
            marker=dict(size=7, color="#22D3EE"),
            fill="tozeroy",
            fillcolor="rgba(34, 211, 238, 0.10)",
            hovertemplate="%{x}: %{y:,}<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
    )
    return fig

    

def funnel_chart(stages, values):
    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=values,
            textinfo="value+percent initial",
            textfont=dict(color="#FFFFFF"),
            marker=dict(color=["#6C63FF", "#8B5CF6", "#A855F7", "#22D3EE"]),
            connector=dict(line=dict(color="rgba(255,255,255,0.10)")),
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=320,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
    )
    return fig




def dual_line_chart(labels, primary, secondary, primary_name, secondary_name):
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=secondary,
            name=secondary_name,
            mode="lines",
            line=dict(color="#22D3EE", width=2, shape="spline"),
            hovertemplate="%{x}: %{y:,} " + secondary_name + "<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=primary,
            name=primary_name,
            mode="lines",
            line=dict(color="#8B8DFF", width=3, shape="spline"),
            fill="tozeroy",
            fillcolor="rgba(108, 99, 255, 0.12)",
            hovertemplate="%{x}: %{y:,} " + primary_name + "<extra></extra>",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(color="#8B8FB0"),
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        legend=dict(orientation="h", y=1.12, font=dict(color="#C9CCE8")),
    )
    return fig