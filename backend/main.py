import altair as alt
import pandas as pd
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

# Daten laden und Zeitformat anpassen
daten = pd.read_csv(Path(__file__).resolve().parent / "Gesamtdatensatz.csv")
daten["zeit"] = pd.to_datetime(daten["timestamp"], utc=True).dt.tz_convert(
    "Europe/Zurich"
)
daten["stunde"] = daten["zeit"].dt.hour
daten["wochentag"] = daten["zeit"].dt.day_name()


# Fehlmessungen entfernen: keine Erwachsenen, aber Kinder gezählt
fehler = (daten["adult_pedestrians_count"] == 0) & (
    daten["child_pedestrians_count"] > 0
)
daten = daten[~fehler]

# auf drei Bahnhofstrasse-Standorte filtern und mir Kurzname ergänzen
namen = {
    "Bahnhofstrasse (Nord)": "Nord",
    "Bahnhofstrasse (Mitte)": "Mitte",
    "Bahnhofstrasse (Süd)": "Süd",
}
bahnhofstrasse = daten[daten["location_name"].isin(namen)].copy()
bahnhofstrasse["ort"] = bahnhofstrasse["location_name"].map(namen)

tage = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Fokusfrage: Spec OHNE Daten
@app.get("/api/fokus/spec")
def fokus_spec():
    daten_platzhalter = alt.NamedData(name="heatmap")
    brush2 = alt.selection_interval()

    heatmap = (
        alt.Chart(daten_platzhalter)
        .mark_rect()
        .encode(
            x=alt.X("stunde:O", title="Uhrzeit"),
            y=alt.Y("wochentag:O", sort=tage, title=None),
            row=alt.Row("ort:N", sort=["Nord", "Mitte", "Süd"]),
            color=alt.condition(
                brush2,
                alt.Color(
                    "anteil_kinder:Q",
                    title="Anteil Kinder (%)",
                    scale=alt.Scale(scheme="blues", domain=[0, 5], clamp=True),
                ),
                alt.value("lightgray"),
            ),
        )
        .add_params(brush2)
    )

    balken2 = (
        alt.Chart(daten_platzhalter)
        .transform_filter(brush2)
        .transform_aggregate(
            kinder="sum(child_pedestrians_count)",
            total="sum(pedestrians_count)",
            groupby=["ort"],
        )
        .transform_calculate(anteil="datum.kinder / datum.total * 100")
        .mark_bar()
        .encode(
            x=alt.X("anteil:Q", title="Anteil Kinder im gewählten Zeitfenster (%)"),
            y=alt.Y("ort:N", sort=["Nord", "Mitte", "Süd"], title=None),
            tooltip=[
                alt.Tooltip("ort:N", title="Ort"),
                alt.Tooltip("kinder:Q", title="Kinder"),
                alt.Tooltip("total:Q", title="Fussgänger total", format=",.0f"),
                alt.Tooltip("anteil:Q", title="Anteil Kinder", format=".2f"),
            ],
        )
        .properties(width=500)
    )

    return (heatmap & balken2).to_dict()


# Daten für Fokusfrage aggregieren und an Frontend senden
@app.get("/api/fokus/data")
def fokus_data():
    heat = bahnhofstrasse.groupby(["ort", "wochentag", "stunde"], as_index=False)[
        ["child_pedestrians_count", "pedestrians_count"]
    ].sum()
    heat["anteil_kinder"] = (
        heat["child_pedestrians_count"] / heat["pedestrians_count"] * 100
    ).round(2)
    return Response(heat.to_json(orient="records"), media_type="application/json")

#Erkundungsvisualisierung:
@app.get("/chart")
def get_chart():
    agg = (
        daten.groupby("location_name", as_index=False)["pedestrians_count"]
        .sum()
    )

    chart = (
        alt.Chart(agg)
        .mark_bar()
        .encode(
            x=alt.X("location_name:N", title="Standort"),
            y=alt.Y("pedestrians_count:Q", title="Passanten"),
            tooltip=["location_name:N", "pedestrians_count:Q"],
        )
        .properties(width=1000, height=600)
        .interactive()
    )
    return chart.to_dict()