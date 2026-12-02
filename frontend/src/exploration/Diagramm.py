import altair as alt
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

BASE = "https://cdn.jsdelivr.net/npm/vega-datasets@v1.29.0/data/"

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/chart")
def get_chart():
    chart = (
        alt.Chart(BASE + "cars.json")
        .mark_point()
        .encode(
            x="Horsepower:Q",
            y="Miles_per_Gallon:Q",
            color="Origin:N",
            tooltip=["Name:N", "Horsepower:Q", "Miles_per_Gallon:Q"],
        )
        .properties(width=500, height=300)
        .interactive()
    )
    return chart.to_dict()