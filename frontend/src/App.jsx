import { Typography } from "@mui/material";
import FokusSeite from "./fokusfrage/fokusseite";
import ExplorationSeite from "./exploration/explorationseite";
import "./App.css";




export default function App() {
  return (
    <div className="app">
    <header> <Typography variant="h4">Passantenfrequenzen Bahnhofstrasse Zürich </Typography> </header>         
      <main>
        <FokusSeite />
        <ExplorationSeite />
      </main>
<footer>
        Daten: „Passantenfrequenzen an der Bahnhofstrasse – Stundenwerte“,
        hystreet.com / {" "}
        <a
          href="https://data.stadt-zuerich.ch/dataset/hystreet_fussgaengerfrequenzen"
          target="_blank"
          rel="noreferrer"
        >
          Open Data Stadt Zürich
        </a>{" "}
        (Lizenz CC BY) · Kartenhintergrund © OpenStreetMap-Mitwirkende ·
        Projektarbeit WID, FHNW HS 26
      </footer>
    </div>
  );
}