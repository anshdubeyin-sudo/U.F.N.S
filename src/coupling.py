import plotly.graph_objects as go
import streamlit as st


def show_coupling(selected):
    if "steps" not in selected:
        return
    steps = selected["steps"]
    hours = list(range(-23, 7))

    st.divider()
    st.subheader(f"Drainage and rainfall coupling: {selected['name']}")

    fig = go.Figure()
    fig.add_bar(x=hours, y=[s["inflow"] for s in steps], name="Runoff coming in",
                marker_color="#38bdf8")
    fig.add_scatter(x=hours, y=[s["capacity"] for s in steps], name="Drain capacity",
                    line=dict(color="#22c55e", dash="dash"))
    fig.add_scatter(x=hours, y=[s["stored"] for s in steps], name="Water stored",
                    line=dict(color="#ef4444", width=3), fill="tozeroy")
    fig.add_vline(x=0.5, line_dash="dot", annotation_text="Forecast",
                  annotation_position="top left")
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", height=420,
                      xaxis_title="Hour", yaxis_title="mm",
                      hovermode="x unified",
                      legend=dict(orientation="h", y=1.15, x=0),
                      margin=dict(l=10, r=10, t=70, b=10))
    fig.update_traces(hovertemplate="%{y:.2f} mm")
    st.plotly_chart(fig, width="stretch", theme=None)

    peak_hour = max(hours, key=lambda h: steps[h + 23]["stored"])
    hour = st.slider("Inspect an hour", -23, 6, peak_hour)
    s = steps[hour + 23]
    st.info(f"Previous {s['previous']:.2f} + runoff {s['inflow']:.2f} "
            f"− drain {s['capacity']:.2f} → stored water {s['stored']:.2f} mm "
            "(never below 0)")