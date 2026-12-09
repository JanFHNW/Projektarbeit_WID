import altair as alt
import pandas as pd
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

# Daten laden und Zeitformat anpassen
daten = pd.read_csv("Gesamtdatensatz.csv")
daten["zeit"] = pd.to_datetime(daten["timestamp"], utc=True).dt.tz_convert(
    "Europe/Zurich"
)
daten["stunde"] = daten["zeit"].dt.hour
daten["wochentag"] = daten["zeit"].dt.day_name()


# Fehlmessungen entfernen: keine Erwachsenen, aber Kinder gezählt, dies macht kein Sinn
fehler = (daten["adult_pedestrians_count"] == 0) & (
    daten["child_pedestrians_count"] > 0
)
daten = daten[~fehler]  # ~ = "nicht": alle Zeilen behalten, die keine Fehlmessung sind

# auf drei Bahnhofstrasse-Standorte filtern und mir Kurzname ergänzen
namen = {
    "Bahnhofstrasse (Nord)": "Nord",
    "Bahnhofstrasse (Mitte)": "Mitte",
    "Bahnhofstrasse (Süd)": "Süd",
}
bahnhofstrasse = daten[daten["location_name"].isin(namen)].copy()
bahnhofstrasse["ort"] = bahnhofstrasse["location_name"].map(namen)

# tage später für headmap
tage = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5174"
    ],  # Wer darf zugreifen: nur das Frontend auf Port 5174
    allow_methods=["GET"],  # Welche Methoden erlaubt sind: get
    allow_headers=["*"],  # Welche Header das Frontend mitschicken darf: alle
)


# Fokusfrage: Spec OHNE Daten
@app.get("/api/fokus/spec")
def fokus_spec():
    daten_platzhalter = alt.NamedData(name="heatmap")

    brush2 = alt.selection_interval()  # erstellt eine Auswahl per Rechteck

    heatmap = (
        alt.Chart(daten_platzhalter)
        .mark_rect()
        .encode(
            x=alt.X("stunde:O", title="Uhrzeit"),
            y=alt.Y(
                "wochentag:O", sort=tage, title=None
            ),  # Wochentage werden nach obiger Definition sortiert
            row=alt.Row(
                "ort:N", sort=["Nord", "Mitte", "Süd"]
            ),  # erstellt für jeden ort eine eigene head map
            color=alt.condition(
                brush2,  # WENN: Feld liegt in der Auswahl
                alt.Color(  # DANN: Farbe nach Kinderanteil
                    "anteil_kinder:Q",
                    title="Anteil Kinder (%)",
                    scale=alt.Scale(scheme="blues", domain=[0, 5], clamp=True),
                ),
                alt.value("lightgray"),  # SONST: hellgrau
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
