# Assumed demo values, not measured drain data
CAPACITY = {"Good": 5.0, "Moderate": 3.0, "Poor": 1.5}  # mm per hour drained
RUNOFF = {1: 0.6, 2: 0.75, 3: 0.9}  # share of rain that runs off


def calculate_risk(rain_past_24h, rain_next_6h, drainage, geo_risk,
                   hourly=None, blockage=0):
    """Couples hourly rainfall with drainage capacity. Demo index, not a probability."""
    if rain_past_24h < 0 or rain_next_6h < 0:
        raise ValueError("Rainfall cannot be negative.")
    if not 0 <= blockage <= 80:
        raise ValueError("Blockage must be between 0 and 80.")

    if hourly is None:  # simulation: spread the rain evenly
        hourly = [rain_past_24h / 24] * 24 + [rain_next_6h / 6] * 6

    capacity = CAPACITY[drainage] * (1 - blockage / 100)
    stored = 0.0
    peak = 0.0
    steps = []
    for rain in hourly:
        previous = stored
        inflow = rain * RUNOFF[int(geo_risk)]
        stored = max(0.0, previous + inflow - capacity)
        peak = max(peak, stored)
        steps.append({"previous": previous, "inflow": inflow,
                      "capacity": capacity, "stored": stored})

    index = min(100, round(peak * 4))
    level = "Red" if index >= 65 else "Yellow" if index >= 35 else "Green"
    return {"index": index, "level": level, "excess_mm": peak, "steps": steps}