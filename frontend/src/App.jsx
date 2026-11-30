import Header from "./komponenten/header";
import FokusSeite from "./fokusfrage/fokusseite";
import ExplorationSeite from "./exploration/explorationseite";
import "./App.css";




export default function App() {
  return (
    <div className="app">
      <Header />                
      <main>
        <FokusSeite />
        <ExplorationSeite />
      </main>
      <footer>Projektarbeit WID</footer>
    </div>
  );
}