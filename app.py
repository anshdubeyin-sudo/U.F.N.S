from pathlib import Path
from src.test_alert import show_test_alert
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from src.charts import forecast_chart, risk_chart
from src.coupling import show_coupling
from src.features import show_extras
from src.map_view import build_map
from src.risk_engine import calculate_risk
from src.weather import WeatherError, fetch_weather

BASE = Path(__file__).parent
ADVICE = {
    "Green": "Low risk under this demo model.",
    "Yellow": "Moderate risk. Stay alert for waterlogging.",
    "Red": "High risk. Avoid low-lying roads and underpasses.",
}

st.set_page_config(page_title="Urban Flood Nowcasting", layout="wide")
css = (BASE / "assets" / "style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


@st.cache_data(ttl=600)
def load_weather(latitude, longitude):
    return fetch_weather(latitude, longitude)


def alert(level, text):
    st.markdown(f'<div class="alert {level}"><b>{level.upper()}</b>: {text}</div>',
                unsafe_allow_html=True)


def set_preset(past_mm, next_mm):
    st.session_state.update(simulate=True, sim_past=past_mm, sim_next=next_mm)


# Sidebar
areas = pd.read_csv(BASE / "data" / "neighborhoods.csv")
st.sidebar.markdown(
    '<div style="font-size:1.25rem;font-weight:700;padding-bottom:8px;'
    'border-bottom:1px solid #1e3a5f">Scenario Studio</div>',
    unsafe_allow_html=True)
name = st.sidebar.selectbox("Neighbourhood", areas["name"])
if st.sidebar.button("Refresh data"):
    st.cache_data.clear()

simulate = st.sidebar.toggle("Simulation mode", key="simulate")
city_wide = st.sidebar.toggle("Apply simulation to entire city", value=True)

st.sidebar.caption("Stress-test presets")
st.sidebar.button("Light Drizzle", on_click=set_preset, args=(5, 3))
st.sidebar.button("Heavy Monsoon (80mm)", on_click=set_preset, args=(40, 80))
st.sidebar.button("Cloudburst (150mm)", on_click=set_preset, args=(30, 150))

st.session_state.setdefault("sim_past", 30)
st.session_state.setdefault("sim_next", 20)
if simulate:
    sim_past = st.sidebar.slider("Simulated rain, past 24 h (mm)", 0, 150, key="sim_past")
    sim_next = st.sidebar.slider("Simulated rain, next 6 h (mm)", 0, 150, key="sim_next")

blockage = st.sidebar.slider("Drainage blockage (%)", 0, 80, 0, key="blockage")

# Calculate risk for every neighbourhood
results = []
for area in areas.to_dict("records"):
    try:
        weather = load_weather(area["latitude"], area["longitude"])
    except WeatherError:
        weather = None

    simulated = simulate and (city_wide or area["name"] == name)
    if simulated:
        past, upcoming, hourly = sim_past, sim_next, None
    elif weather:
        past, upcoming = weather["rain_past_24h"], weather["rain_next_6h"]
        hourly = weather["hourly"]
    else:
        results.append({**area, "weather": None, "index": None, "level": "No data"})
        continue

    risk = calculate_risk(past, upcoming, area["drainage"], area["geo_risk"],
                          hourly, blockage)
    results.append({**area, **risk, "weather": weather, "past": past, "next": upcoming,
                    "blockage": blockage,
                    "source": "Simulated" if simulated else "Live model"})

selected = next(r for r in results if r["name"] == name)
weather = selected["weather"]

# Header
st.title("Urban Flood Nowcasting Platform")
if simulate:
    scope = "all areas" if city_wide else f"{name} only"
    st.warning(f"SIMULATION MODE ({scope}): these are not real conditions.")
if blockage:
    st.warning(f"WHAT-IF: {blockage}% drain blockage is assumed for all areas.")
if weather:
    st.caption(f"Open-Meteo model data for {name}, as of {weather['time']:%d %b %Y, %H:%M}")
else:
    st.error("Live weather unavailable. Check your internet and press Refresh data.")

overview, forecast, about = st.tabs(["Overview and map", "Rainfall forecast", "About the model"])

with overview:
    if weather:
        a, b, c = st.columns(3)
        a.metric("Temperature", f"{weather['temperature']} °C")
        b.metric("Humidity", f"{weather['humidity']} %")
        c.metric("Current precipitation (live)", f"{weather['rain_now']} mm")

    left, right = st.columns([2, 1])
    with left:
        st.subheader("Risk map")
        st_folium(build_map(results, name), height=520,
                  use_container_width=True, returned_objects=[])
    with right:
        with st.container(border=True):
            st.subheader("Risk assessment")
            if selected["index"] is None:
                st.info("No data to assess.")
            else:
                st.metric("Flood Risk Index (demo)", f"{selected['index']} / 100")
                st.metric("Rain, past 24 hours", f"{selected['past']:.1f} mm")
                st.metric("Rain, next 6 hours", f"{selected['next']:.1f} mm")
                alert(selected["level"], ADVICE[selected["level"]])
                st.markdown(
                    f"**Drainage:** {selected['drainage']}  \n"
                    f"**Geographic rating:** {selected['geo_risk']}  \n"
                    f"**Effective drain capacity:** "
                    f"{selected['steps'][0]['capacity']:.2f} mm/h")

    st.subheader("Alerts and warnings")
    show_test_alert(results)
    warnings = [r for r in results if r["level"] in ("Red", "Yellow")]
    for r in sorted(warnings, key=lambda r: r["index"], reverse=True):
        alert(r["level"], f"{r['name']} (index {r['index']})")
    if any(r["index"] is None for r in results):
        st.info("Some neighbourhoods have no data.")
    elif not warnings:
        alert("Green", "No neighbourhood is at Yellow or Red.")
    st.plotly_chart(risk_chart(results), width="stretch", theme=None)

with forecast:
    if weather:
        st.caption("Live forecast. Simulation sliders do not change this chart.")
        st.plotly_chart(forecast_chart(weather["forecast"]), width="stretch", theme=None)
        st.metric("Total forecast, next 48 hours",
                  f"{weather['forecast']['precipitation'].sum():.1f} mm")
    else:
        st.info("Forecast unavailable.")

with about:
    st.write("Drain capacity is reduced by the blockage percentage. Each hour: stored water = "
             "previous water + rain × runoff share − effective capacity (never below zero). "
             "Index = peak stored water (mm) × 4, maximum 100. Yellow starts at 35, Red at 65.")
    st.write("This is a demonstration index with assumed area ratings. "
             "It is not a validated flood probability or an official warning.")

show_coupling(selected)
show_extras(results, selected)