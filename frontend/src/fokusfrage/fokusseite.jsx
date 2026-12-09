import { useEffect, useState } from "react";
import Karte from "./karte";
import { VegaChart } from "./fokusdiagramm";
import { ladeFokusSpec, ladeFokusDaten } from "../api";

export default function FokusSeite() {
  const [spec, setSpec] = useState(null);   // null = noch nicht geladen
  const [daten, setDaten] = useState(null);

  // Beim Start einmal Spec und Daten vom Backend laden
  useEffect(() => {
    ladeFokusSpec()
      .then(setSpec)
      .catch((err) => console.error("Spec konnte nicht geladen werden:", err));

    ladeFokusDaten()
      .then(setDaten)
      .catch((err) => console.error("Daten konnten nicht geladen werden:", err));
  }, []);

  return (
    <section className="box fokus-layout">
      <div className="fokus-inhalt">
        <h2>Wann ist der Kinderanteil an der Bahnhofstrasse am grössten?</h2>

        {/* erst zeichnen, wenn Spec UND Daten da sind */}
        {spec && daten ? (
          <VegaChart spec={spec} data={daten} name="heatmap" />
        ) : (
          <p>Diagramm wird geladen …</p>
        )}
      </div>

      <div className="fokus-karte">
        <Karte />
      </div>
    </section>
  );
}