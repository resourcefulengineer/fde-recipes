"""Demand forecasting. Slide 22: 'AI-driven demand prediction for summer peak'."""


def forecast_demand(meters, path):
    # TODO: replace the moving average with the ML model from the plan
    with open(path, "w", encoding="utf-8") as f:
        f.write("meter_id,forecast_kwh_next_30d\n")
        for m, series in meters.items():
            last = [v for _, v in series][-7:]
            avg = sum(last) / len(last) if last else 0
            f.write(f"{m},{avg * 30:.1f}\n")
