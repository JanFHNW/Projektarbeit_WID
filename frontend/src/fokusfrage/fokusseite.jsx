import { useEffect, useState } from "react";
import Karte from "./karte";
import { VegaChart } from "./fokusdiagramm";
import { ladeFokusSpec, ladeFokusDaten } from "../api";
import { Alert } from "@mui/material";

export default function FokusSeite() {
  const [spec, setSpec] = useState(null);   // null = noch nicht geladen
  const [daten, setDaten] = useState(null);
  const [fehler, setFehler] = useState(false);

  // Beim Start einmal Spec und Daten vom Backend laden
  useEffect(() => {
  ladeFokusSpec()
    .then(setSpec)
    .catch((err) => {
      console.error("Spec konnte nicht geladen werden:", err);
      setFehler(true);
    });

  ladeFokusDaten()
    .then(setDaten)
    .catch((err) => {
      console.error("Daten konnten nicht geladen werden:", err);
      setFehler(true);
    });
}, []);

  return (
    <section className="box fokus-layout">
      <div className="fokus-inhalt">
        <h2>Wann ist der Kinderanteil an der Bahnhofstrasse am grössten?</h2>
        <p className="hinweis">
  Tipp: Ziehe mit der Maus ein Rechteck in der Heatmap, um ein Zeitfenster
  auszuwählen. Die Balken unten zeigen dann den Kinderanteil pro Ort für
  diese Auswahl. Doppelklick setzt die Auswahl zurück.
</p>

        {/* zuerst Fehler, dann Diagramm, sonst Ladetext */}
        {fehler ? (
          <Alert severity="error">
            Server nicht erreichbar – läuft das Backend?
          </Alert>
        ) : spec && daten ? (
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