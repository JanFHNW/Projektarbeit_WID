import altair as alt
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from datetime import date




app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

df = pd.read_csv("Gesamtdatensatz.csv", usecols=["timestamp", "location_name", "pedestrians_count"])
df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True).dt.tz_convert("Europe/Zurich")

@app.get("/chart")
def get_chart():
    agg = (
        df.groupby("location_name", as_index=False)["pedestrians_count"]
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