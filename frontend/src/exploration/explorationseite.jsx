// Elternkomponente: merkt sich die Auswahl und lädt die Dropdown-Einträge
import { useState, useEffect } from "react";
import Sidebar from "./sidebar.jsx";
import Diagramm from "./diagramm.jsx";
import { Button } from "@mui/material";

export default function ExplorationSeite() {
  const [ort, setOrt] = useState("Mitte");
  const [zeitraum, setZeitraum] = useState("Tag");
  const [datum, setDatum] = useState("2021-10-15");
  const [anzeige, setAnzeige] = useState("anteil");     // "anteil" oder "zahlen"
  const [werte, setWerte] = useState(["Insgesamt"]);    // angehakte Balken
  const [optionen, setOptionen] = useState([]);         // Einträge im Dropdown
   
  const zuruecksetzen = () => {
    setOrt("Mitte");
    setZeitraum("Tag");
    setDatum("2021-10-15");
    setAnzeige("anteil");
    setWerte(["Insgesamt"]);
  };

  // Neue Einträge laden, wenn Ort oder Zeitraum wechselt
  useEffect(() => {
    const abbruch = new AbortController();
    const params = new URLSearchParams({ ort, zeitraum });

    fetch(`http://localhost:8000/api/optionen?${params}`, { signal: abbruch.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(r)))
      .then((liste) => {
        setOptionen(liste);
        // Zeitraum wählen, in dem das bisherige Datum liegt (sonst den ersten)
        setDatum((alt) => {
          const treffer = liste.filter((o) => o.wert <= alt).at(-1) ?? liste[0];
          return treffer ? treffer.wert : alt;
        });
      })
      .catch((e) => {
        if (e.name !== "AbortError") console.error(e);
      });

    return () => abbruch.abort();
  }, [ort, zeitraum]);

  return (
    <div className="ExplorationSeite" style={{ display: "flex" }}>
      <Sidebar
        ort={ort} setOrt={setOrt}
        zeitraum={zeitraum} setZeitraum={setZeitraum}
        datum={datum} setDatum={setDatum} optionen={optionen}
        anzeige={anzeige} setAnzeige={setAnzeige}
        werte={werte} setWerte={setWerte}
      />
      <div style={{ flex: 1, minWidth: 0, padding: 16 }}>
        <h2>Exploration</h2>
          <Button variant="outlined" size="small" onClick={zuruecksetzen} sx={{ mb: 2 }}>
          Filter zurücksetzen
        </Button>
        <Diagramm ort={ort} zeitraum={zeitraum} datum={datum}
          anzeige={anzeige} werte={werte} />
      </div>
    </div>
  );
}