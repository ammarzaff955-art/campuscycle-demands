"""Deterministic summaries for the dashboard and assistant."""
import pandas as pd
import re

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
WEATHER_NAMES = {1: "Clear", 2: "Mist / cloudy", 3: "Light rain / snow", 4: "Heavy rain / snow"}
SEASON_NAMES = {1: "Spring", 2: "Summer", 3: "Fall", 4: "Winter"}


def chart_summaries(data: pd.DataFrame) -> dict:
    d = data.assign(timestamp=pd.to_datetime(data["datetime"]))
    d = d.assign(hour=d.timestamp.dt.hour, weekday=d.timestamp.dt.day_of_week)
    heatmap = d.groupby(["weekday", "hour"])["count"].mean().round(1)
    day_type = d.groupby(["hour", "workingday"])["count"].mean().round(1)
    weather = d.groupby("weather")["count"].agg(["mean", "size"])
    return {
        "heatmap": [{"day": int(day), "hour": int(hour), "count": float(value)}
                    for (day, hour), value in heatmap.items()],
        "day_types": [
            {"hour": int(hour),
             "working": float(day_type.get((hour, 1))) if (hour, 1) in day_type else None,
             "non_working": float(day_type.get((hour, 0))) if (hour, 0) in day_type else None}
            for hour in sorted(d.hour.unique())
        ],
        "weather_averages": [
            {"weather": WEATHER_NAMES.get(int(code), str(code)),
             "count": round(float(row["mean"]), 1), "hours": int(row["size"])}
            for code, row in weather.iterrows()
        ],
    }


def answer_analytics(question: str, data: pd.DataFrame):
    """Answer supported aggregate questions from data, with explicit scope."""
    q = question.lower()
    if not any(word in q for word in ("highest", "lowest", "peak", "average", "total", "most", "least", "when")):
        return None
    if any(word in q for word in ("why", "predict", "forecast", "tomorrow", "next ")):
        return None
    d = data.assign(timestamp=pd.to_datetime(data["datetime"]))
    if d.empty:
        return None
    scope = []
    years = set(re.findall(r"\b20\d{2}\b", q))
    if years:
        d = d[d.timestamp.dt.year.isin([int(y) for y in years])]
        scope.append(" and ".join(sorted(years)))
    for code, name in SEASON_NAMES.items():
        if re.search(r"\b" + name.lower() + r"\b", q):
            d = d[d.season == code]
            scope.append(name)
    nonworking = bool(re.search(r"\b(non[- ]working|nonworking|non[- ]work)\b", q))
    working = bool(re.search(r"(?<!non-)(?<!non )\bworking days?\b", q)) and not nonworking
    if nonworking or working:
        d = d[d.workingday == (0 if nonworking else 1)]
        scope.append("non-working days" if nonworking else "working days")
    dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", q)
    if dates:
        try:
            bounds = sorted(pd.to_datetime(dates))
            d = d[(d.timestamp.dt.normalize() >= bounds[0]) & (d.timestamp.dt.normalize() <= bounds[-1])]
            scope.append(" to ".join(sorted(set(dates))))
        except (ValueError, TypeError):
            return {"answer": "Please provide valid dates in YYYY-MM-DD format.", "sources": []}
    if d.empty:
        return {"answer": "No training records match that scope.", "sources": []}
    low = any(word in q for word in ("lowest", "least"))
    if "hour" in q or "time of day" in q or ("when" in q and "demand" in q):
        values = d.groupby(d.timestamp.dt.hour)["count"].mean().sort_values(ascending=low)
        parts = [f"{int(hour):02d}:00 ({value:.1f} rentals/hour)" for hour, value in values.head(3).items()]
        answer = ("Lowest" if low else "Highest") + " average demand by hour: " + ", ".join(parts) + "."
    elif "weather" in q:
        values = d.groupby("weather")["count"].mean().sort_values(ascending=low)
        parts = [f"{WEATHER_NAMES.get(int(k), str(k))} ({v:.1f} rentals/hour)" for k, v in values.items()]
        answer = "Average demand by weather: " + ", ".join(parts) + "."
    elif "season" in q:
        values = d.groupby("season")["count"].mean().sort_values(ascending=low)
        parts = [f"{SEASON_NAMES.get(int(k), str(k))} ({v:.1f} rentals/hour)" for k, v in values.items()]
        answer = "Average demand by season: " + ", ".join(parts) + "."
    elif "weekday" in q or "day of the week" in q:
        values = d.groupby(d.timestamp.dt.day_of_week)["count"].mean().sort_values(ascending=low)
        parts = [f"{DAY_NAMES[int(k)]} ({v:.1f} rentals/hour)" for k, v in values.items()]
        answer = "Average demand by day of week: " + ", ".join(parts) + "."
    elif "working" in q:
        values = d.groupby("workingday")["count"].mean()
        parts = [f"{'Working' if k == 1 else 'Non-working'} days: {v:.1f} rentals/hour" for k, v in values.items()]
        answer = "; ".join(parts) + "."
    elif "total" in q and "rental" in q and not any(w in q for w in ("month", "year")):
        answer = f"The dataset contains {int(d['count'].sum()):,} total rentals."
    else:
        return None
    scope_text = "Calculated for " + ", ".join(scope) + "." if scope else "Calculated across the full training dataset."
    return {"answer": answer + " " + scope_text,
            "sources": [{"title": "CampusCycle dataset analytics",
                         "snippet": "Computed from the training data using pandas aggregations."}]}
