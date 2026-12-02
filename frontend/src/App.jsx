import { Typography } from "@mui/material";
import FokusSeite from "./fokusfrage/fokusseite";
import ExplorationSeite from "./exploration/explorationseite";
import "./App.css";




export default function App() {
  return (
    <div className="app">
    <header> <Typography variant="h4">Wann ist der Anteil der Kinder im Vergleich zu den erwachsenen Fussgängern am grössten? </Typography> </header>         
      <main>
        <FokusSeite />
        <ExplorationSeite />
      </main>
      <footer>Projektarbeit WID</footer>
    </div>
  );
}