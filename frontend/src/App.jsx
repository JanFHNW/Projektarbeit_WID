
import FokusSeite from "./fokusfrage/fokusseite";
import ExplorationSeite from "./exploration/explorationseite";
import "./App.css";




export default function App() {
  return (
    <div className="app">
      import { Typography } from "@mui/material";
    <header> <Typography variant="h4">Passantenfrequenzen Bahnhofstrasse Zürich</Typography> </header>         
      <main>
        <FokusSeite />
        <ExplorationSeite />
      </main>
      <footer>Projektarbeit WID</footer>
    </div>
  );
}