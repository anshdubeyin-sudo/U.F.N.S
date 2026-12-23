import pandas as pd
import streamlit as st

TIPS = {
    "Red": ["Move vehicles and valuables to higher ground.",
            "Do not enter underpasses or flowing water.",
            "Switch off power if water may reach sockets, only if safe to do so.",
            "In an emergency, call 112."],
    "Yellow": ["Avoid low-lying roads and plan another route.",
               "Charge your phone and keep a torch ready.",
               "Clear waste from drain openings only before water collects."],
    "Green": ["No urgent action needed.",
              "Check the forecast again before long trips."],
}
BADGES = {
    "Red": "background-color: #ef4444; color: white; font-weight: bold",
    "Yellow": "background-color: #facc15; color: black; font-weight: bold",
    "Green": "background-color: #22c55e; color: black; font-weight: bold",
}


def show_extras(results, selected):
    st.divider()
    st.subheader("City summary")
    levels = [r["level"] for r in results]
    for column, level in zip(st.columns(3), ["Red", "Yellow", "Green"]):
        column.metric(f"{level} areas", levels.count(level))

    table = pd.DataFrame([{
        "Neighbourhood": r["name"],
        "Drainage": r["drainage"],
        "Blockage %": r.get("blockage"),
        "Risk index": r["index"],
        "Level": r["level"],
        "Rain data": r.get("source", "No data"),
    } for r in results])

    styled = table.style.map(lambda v: BADGES.get(v, ""), subset=["Level"])
    st.dataframe(styled, hide_index=True, width="stretch")
    st.download_button("Download report (CSV)", table.to_csv(index=False),
                       file_name="flood_demo_report.csv", mime="text/csv")

    level = selected["level"]
    if level not in TIPS:
        return
    st.subheader(f"What to do in {selected['name']} ({level})")
    for tip in TIPS[level]:
        st.markdown(f"- {tip}")

    