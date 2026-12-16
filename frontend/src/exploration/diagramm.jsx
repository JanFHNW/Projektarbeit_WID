// Holt das Diagramm vom Backend und zeigt es an
import { useState, useEffect } from "react";
import { VegaEmbed } from "react-vega";
import { CircularProgress, Alert } from "@mui/material";

export default function Diagramm({ ort, zeitraum, datum, anzeige, werte }) {
  const [spec, setSpec] = useState(null);    // Diagramm-JSON vom Backend
  const [fehler, setFehler] = useState("");  // Fehlermeldung
  const nichtsGewaehlt = anzeige === "zahlen" && werte.length === 0;

  // läuft beim Start und immer, wenn sich eine Auswahl ändert
  useEffect(() => {
    if (nichtsGewaehlt) return; // nichts angehakt: nichts laden
    const abbruch = new AbortController();
    setSpec(null);
    setFehler("");

    const params = new URLSearchParams({ ort, zeitraum, datum, anzeige });
    werte.forEach((w) => params.append("werte", w)); // werte=Kinder&werte=...

    fetch(`http://localhost:8000/chart?${params}`, { signal: abbruch.signal })
      .then(async (antwort) => {
        const daten = await antwort.json();
        if (!antwort.ok) throw new Error(daten.detail);
        setSpec(daten);
      })
      .catch((e) => {
         if (e.name === "AbortError") return;      // eigene Abbrüche ignorieren
        if (e instanceof TypeError) {
          setFehler("Server nicht erreichbar – läuft das Backend?");
        } else {
          setFehler(String(e.message));           // Meldung vom Backend
        }
      });

    return () => abbruch.abort(); // alte Anfrage abbrechen
  }, [ort, zeitraum, datum, anzeige, werte, nichtsGewaehlt]);

  if (nichtsGewaehlt) return <Alert severity="info">Bitte mindestens einen Wert wählen.</Alert>;
  if (fehler) return <Alert severity="warning">{fehler}</Alert>;
  if (!spec) return <CircularProgress />; // Ladekreis
  return <VegaEmbed spec={spec} style={{ width: "100%" }} />;
}