"""Phase 1 board dashboard. From slide 14 of the plan."""
import html


def build_dashboard(meters, flags, path):
    rows = "".join(f"<tr><td>{html.escape(m)}</td><td>{html.escape(r)}</td></tr>" for m, r in flags)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"<html><body><h1>Barq Meter Insights</h1><p>{len(meters)} meters monitored</p>"
                f"<table>{rows}</table><p>Forecast and billing modules: coming in phase 2.</p></body></html>")
