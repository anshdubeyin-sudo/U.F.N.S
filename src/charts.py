import plotly.graph_objects as go

from src.map_view import COLORS


def style(fig, title, y_title, y_max):
    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis_title=y_title,
        yaxis_range=[0, y_max],
        height=360,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def forecast_chart(forecast):
    rain = forecast["precipitation"]
    fig = go.Figure(go.Bar(x=forecast["time"], y=rain, marker_color="#22d3ee"))
    return style(fig, "Hourly rainfall forecast, next 48 hours", "mm", max(5, rain.max() * 1.2))


def risk_chart(results):
    valid = [r for r in results if r["index"] is not None]
    fig = go.Figure(go.Bar(
        x=[r["name"] for r in valid],
        y=[r["index"] for r in valid],
        marker_color=[COLORS[r["level"]] for r in valid],
        text=[r["index"] for r in valid],
    ))
    return style(fig, "Flood Risk Index by neighbourhood", "Index", 110)