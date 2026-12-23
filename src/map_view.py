import folium

COLORS = {"Green": "#22c55e", "Yellow": "#facc15", "Red": "#ef4444"}


def build_map(results, selected_name):
    flood_map = folium.Map(location=[28.662, 77.392], zoom_start=12)

    for r in results:
        selected = r["name"] == selected_name
        score = "-" if r["index"] is None else r["index"]
        folium.CircleMarker(
            location=[r["latitude"], r["longitude"]],
            radius=17 if selected else 11,
            color="#0f172a",
            weight=4 if selected else 2,
            fill=True,
            fill_color=COLORS.get(r["level"], "#94a3b8"),
            fill_opacity=0.9,
            tooltip=f"{r['name']}: {r['level']} ({score})",
        ).add_to(flood_map)

    dark = "<style>.leaflet-tile-pane{filter:invert(1) hue-rotate(180deg) brightness(.9)}</style>"
    flood_map.get_root().header.add_child(folium.Element(dark))
    return flood_map