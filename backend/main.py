"""Gemeinsames Backend für Fokusfrage und Exploration.
Starten mit:  uvicorn main:app --reload
"""

from datetime import date
from functools import lru_cache
from typing import Literal

import altair as alt
import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
# CORS: diese Frontend-Ports dürfen Daten abholen
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


# =====================================================================
# GEMEINSAM: Daten laden (nur EINMAL beim Start)
# =====================================================================
KINDER = "child_pedestrians_count"
ERWACHSENE = "adult_pedestrians_count"

df = pd.read_csv(
    "Gesamtdatensatz.csv",
    usecols=["timestamp", "location_name", "pedestrians_count", ERWACHSENE, KINDER],
)
# Zeit von UTC in Schweizer Zeit umrechnen
zeit = pd.to_datetime(df.pop("timestamp"), utc=True).dt.tz_convert("Europe/Zurich")
df["tag"] = zeit.dt.tz_localize(None).dt.normalize()  # Datum ohne Uhrzeit
df["stunde"] = zeit.dt.hour
df["wochentag"] = zeit.dt.dayofweek.map(
    {
        0: "Montag",
        1: "Dienstag",
        2: "Mittwoch",
        3: "Donnerstag",
        4: "Freitag",
        5: "Samstag",
        6: "Sonntag",
    }
)
# Fehlmessungen entfernen: Kinder gezählt, aber keine Erwachsenen
df = df[~((df[ERWACHSENE] == 0) & (df[KINDER] > 0))]


# =====================================================================
# TEIL 1: FOKUSFRAGE  (/api/fokus/spec und /api/fokus/data)
# =====================================================================
# Nur die drei Bahnhofstrasse-Standorte, mit Kurzname
namen = {
    "Bahnhofstrasse (Nord)": "Nord",
    "Bahnhofstrasse (Mitte)": "Mitte",
    "Bahnhofstrasse (Süd)": "Süd",
}
bahnhofstrasse = df[df["location_name"].isin(namen)].copy()
bahnhofstrasse["ort"] = bahnhofstrasse["location_name"].map(namen)

# Reihenfolge der Wochentage für die Heatmap
tage = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


# Fokusfrage: Spec OHNE Daten
@app.get("/api/fokus/spec")
def fokus_spec():
    daten_platzhalter = alt.NamedData(name="heatmap")
    brush = alt.selection_interval()  # Auswahl per Rechteck

    # Heatmap: eine pro Ort, Farbe = Kinderanteil
    heatmap = (
        alt.Chart(daten_platzhalter)
        .mark_rect()
        .encode(
            x=alt.X("stunde:O", title="Uhrzeit"),
            y=alt.Y("wochentag:O", sort=tage, title=None),
            row=alt.Row("ort:N", sort=["Nord", "Mitte", "Süd"]),
            color=alt.condition(
                brush,  # in der Auswahl: Farbe nach Anteil
                alt.Color(
                    "anteil_kinder:Q",
                    title="Anteil Kinder (%)",
                    scale=alt.Scale(scheme="blues", domain=[0, 5], clamp=True),
                ),
                alt.value("lightgray"),  # sonst: hellgrau
            ),
        )
        .add_params(brush)
    )

    # Balken: Anteil je Ort für das ausgewählte Zeitfenster
    balken = (
        alt.Chart(daten_platzhalter)
        .transform_filter(brush)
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

    return (heatmap & balken).to_dict()


# Daten für die Fokusfrage aggregieren und ans Frontend senden
@app.get("/api/fokus/data")
def fokus_data():
    heat = bahnhofstrasse.groupby(["ort", "wochentag", "stunde"], as_index=False)[
        [KINDER, "pedestrians_count"]
    ].sum()
    heat["anteil_kinder"] = (heat[KINDER] / heat["pedestrians_count"] * 100).round(2)
    return Response(heat.to_json(orient="records"), media_type="application/json")


# =====================================================================
# TEIL 2: EXPLORATION  (/api/optionen und /chart)
# =====================================================================
MONATE = [
    "Jan",
    "Feb",
    "Mär",
    "Apr",
    "Mai",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Okt",
    "Nov",
    "Dez",
]
WOCHENTAGE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]


def zeitfenster(zeitraum, datum):
    """Start (inklusive) und Ende (exklusive) rund um das gewählte Datum."""
    d = pd.Timestamp(datum)
    if zeitraum == "Tag":
        return d, d + pd.DateOffset(days=1)
    if zeitraum == "Woche":
        start = d - pd.DateOffset(days=d.weekday())  # Montag der Woche
        return start, start + pd.DateOffset(days=7)
    if zeitraum == "Monat":
        start = d.replace(day=1)
        return start, start + pd.DateOffset(months=1)
    start = d.replace(month=1, day=1)  # Jahr
    return start, start + pd.DateOffset(years=1)


@lru_cache(maxsize=256)  # gleiche Auswahl wird nicht neu berechnet
def erstelle_chart(ort, zeitraum, anzeige, werte, datum):
    # 1. Filtern nach Ort und Zeitfenster
    start, ende = zeitfenster(zeitraum, datum)
    maske = (
        (df["tag"] >= start)
        & (df["tag"] < ende)
        & df["location_name"].str.contains(ort, regex=False)
    )
    daten = df[maske]
    if daten.empty:
        raise HTTPException(404, "Keine Daten für diese Auswahl")

    # 2. Gruppe bestimmen: Zeitachse ist eine Stufe feiner als der Zeitraum
    if zeitraum == "Tag":
        gruppe, achse = daten["stunde"], "Stunde"
        beschriften = lambda h: f"{h:02d}:00"
    elif zeitraum == "Woche":
        gruppe, achse = daten["tag"], "Tag"
        beschriften = lambda t: f"{WOCHENTAGE[t.weekday()]} {t:%d.%m.}"
    elif zeitraum == "Monat":
        # Montag jeder Woche, damit die Reihenfolge auch im Januar stimmt
        gruppe = daten["tag"] - pd.to_timedelta(daten["tag"].dt.weekday, unit="D")
        achse = "Kalenderwoche"
        beschriften = lambda t: f"KW {t.isocalendar()[1]}"
    else:
        gruppe, achse = daten["tag"].dt.month, "Monat"
        beschriften = lambda m: MONATE[m - 1]

    # 3. Summieren (groupby sortiert die Gruppen automatisch)
    agg = (
        daten.groupby(gruppe.rename("gruppe"))[[ERWACHSENE, KINDER]].sum().reset_index()
    )
    agg["label"] = agg.pop("gruppe").map(beschriften)

    # 4. Total und Kinderanteil berechnen
    agg["total"] = agg[ERWACHSENE] + agg[KINDER]
    agg["anteil"] = (
        (agg[KINDER] / agg["total"].where(agg["total"] > 0) * 100).fillna(0).round(2)
    )

    # 5. Diagramm: entweder Anteil in % oder absolute Zahlen
    name = ort if ort == "Lintheschergasse" else f"Bahnhofstrasse {ort}"
    # sort=None: Reihenfolge der Daten behalten (nicht alphabetisch)
    x = alt.X("label:O", title=achse, sort=None, axis=alt.Axis(labelAngle=-45))

    if anzeige == "anteil":
        titel = "Anteil Kinder"
        chart = (
            alt.Chart(agg)
            .mark_bar(color="#4c6ef5")
            .encode(
                x=x,
                y=alt.Y("anteil:Q", title="Anteil Kinder (%)"),
                tooltip=[
                    alt.Tooltip("label:O", title=achse),
                    alt.Tooltip("anteil:Q", title="Anteil Kinder (%)"),
                    alt.Tooltip(f"{KINDER}:Q", title="Kinder"),
                    alt.Tooltip(f"{ERWACHSENE}:Q", title="Erwachsene"),
                ],
            )
        )
    else:
        titel = "Passanten"
        FARBEN = {"Insgesamt": "#495057", "Erwachsene": "#2f9e44", "Kinder": "#f08c00"}
        # melt: aus mehreren Spalten wird eine Zeile pro Balken
        lang = agg.rename(
            columns={"total": "Insgesamt", ERWACHSENE: "Erwachsene", KINDER: "Kinder"}
        )
        lang = lang.melt(
            id_vars=["label", "anteil"],
            value_vars=list(werte),
            var_name="Gruppe",
            value_name="Anzahl",
        )
        chart = (
            alt.Chart(lang)
            .mark_bar()
            .encode(
                x=x,
                xOffset=alt.XOffset(
                    "Gruppe:N", sort=list(werte)
                ),  # Balken nebeneinander
                y=alt.Y("Anzahl:Q", title="Anzahl Passanten"),
                color=alt.Color(
                    "Gruppe:N",
                    # Legende zeigt nur die angehakten Werte
                    scale=alt.Scale(
                        domain=list(werte), range=[FARBEN[w] for w in werte]
                    ),
                ),
                tooltip=[
                    alt.Tooltip("label:O", title=achse),
                    alt.Tooltip("Gruppe:N"),
                    alt.Tooltip("Anzahl:Q"),
                    alt.Tooltip("anteil:Q", title="Anteil Kinder (%)"),
                ],
            )
        )

    return chart.properties(
        title=f"{titel} – {name} – {zeitraum} ab {start:%d.%m.%Y}",
        width="container",
        height=400,
    ).to_dict()


Ort = Literal["Nord", "Mitte", "Süd", "Lintheschergasse"]
Zeitraum = Literal["Tag", "Woche", "Monat", "Jahr"]


# Einträge für das Dropdown: nur Zeiträume, für die es Daten gibt
@app.get("/api/optionen")
@lru_cache(maxsize=32)
def get_optionen(ort: Ort = "Mitte", zeitraum: Zeitraum = "Tag"):
    t = df.loc[
        df["location_name"].str.contains(ort, regex=False), "tag"
    ].drop_duplicates()
    # jeden Tag auf den Anfang seines Zeitraums setzen
    if zeitraum == "Woche":
        t = t - pd.to_timedelta(t.dt.weekday, unit="D")
    elif zeitraum == "Monat":
        t = t.dt.to_period("M").dt.start_time
    elif zeitraum == "Jahr":
        t = t.dt.to_period("Y").dt.start_time

    def label(d):
        if zeitraum == "Tag":
            return f"{WOCHENTAGE[d.weekday()]} {d:%d.%m.%Y}"
        if zeitraum == "Woche":
            jahr, kw, _ = d.isocalendar()
            return f"KW {kw} / {jahr} (ab {d:%d.%m.})"
        if zeitraum == "Monat":
            return f"{MONATE[d.month - 1]} {d.year}"
        return str(d.year)

    return [{"wert": f"{d:%Y-%m-%d}", "label": label(d)} for d in sorted(t.unique())]


# Diagramm: wird vom Frontend aufgerufen
@app.get("/chart")
def get_chart(
    ort: Ort = "Mitte",
    zeitraum: Zeitraum = "Tag",
    anzeige: Literal["anteil", "zahlen"] = "anteil",
    werte: list[Literal["Insgesamt", "Erwachsene", "Kinder"]] = Query(["Insgesamt"]),
    datum: date = date(2021, 10, 15),
):
    # Tuple statt Liste, damit der Cache funktioniert
    return erstelle_chart(ort, zeitraum, anzeige, tuple(werte), datum)
