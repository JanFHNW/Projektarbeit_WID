# Passantenfrequenzen Bahnhofstrasse Zürich

Projektarbeit im Modul **3050 Webprogrammierung und interaktive Datenvisualisierung** (FHNW, HS 26)
von Vanessa und Jan.

Die Web-Applikation beantwortet eine Fokusfrage zu den Passantenfrequenzen an der Bahnhofstrasse
Zürich und lässt danach den gesamten Datensatz interaktiv erkunden.

---

## Inhalt der Applikation

### Datenbasis
Stündliche Passantenzählungen (Laserscanner) an vier Standorten: Bahnhofstrasse Nord, Mitte, Süd
und Lintheschergasse, von Herbst 2021 bis Sommer 2025. Unterschieden wird zwischen Erwachsenen
und Kindern. Quelle: *Passantenfrequenzen an der Bahnhofstrasse – Stundenwerte*, hystreet.com /
Open Data Stadt Zürich (Lizenz CC BY).

Der Gesamtdatensatz (`backend/Gesamtdatensatz.csv`, ca. 26 MB) wird beim Start des Backends einmal
in einen Pandas-DataFrame geladen. Ans Frontend gehen nur aggregierte Daten bzw. fertige Diagramme.

### Teil 1 – Fokusfrage
> **Wann ist der Anteil der Kinder im Vergleich zu den erwachsenen Fussgängern am grössten?**

- **Heatmap** (Wochentag × Uhrzeit) für die drei Bahnhofstrasse-Standorte; die Farbe zeigt den
  Kinderanteil in Prozent (Skala bis 5 %, höhere Werte in der dunkelsten Farbe).
- **Rechteck-Auswahl (Brush):** Zieht man in der Heatmap ein Rechteck, zeigt das Balkendiagramm
  darunter den Kinderanteil pro Standort für genau dieses Zeitfenster. Doppelklick setzt zurück.
- **Karte** (React-Leaflet) mit den Messstandorten; Name per Tooltip beim Darüberfahren.

**Ergebnis:** Kinder machen nur einen kleinen Teil der Passanten aus (ca. 1–3 %). Der Anteil ist
**am Sonntag** am grössten und tagsüber **am Wochenende morgens (ca. 8–10 Uhr)** am höchsten.
Unter den Standorten hat **Bahnhofstrasse Süd** den grössten Kinderanteil, Nord den kleinsten.
Hohe Werte in der Nacht und frühmorgens beruhen auf sehr wenigen gezählten Personen und sind
deshalb wenig aussagekräftig.

### Teil 2 – Exploration
Freie Erkundung des Gesamtdatensatzes über eine Seitenleiste:

| Steuerelement | Auswahl |
|---|---|
| Ort | Nord, Mitte, Süd, Lintheschergasse |
| Zeitraum | Tag, Woche, Monat, Jahr |
| Datum | Dropdown mit allen Zeiträumen, für die Daten vorhanden sind |
| Darstellung | Kinderanteil in % oder absolute Zahlen |
| Werte (bei absoluten Zahlen) | Insgesamt, Erwachsene, Kinder (mehrere gleichzeitig) |

Die Zeitachse ist jeweils eine Stufe feiner als der gewählte Zeitraum
(Tag → Stunden, Woche → Tage, Monat → Kalenderwochen, Jahr → Monate).

---

## Technologien

| Bereich | Technologie |
|---|---|
| Frontend | React (Vite), MUI, CSS Grid |
| Visualisierung | Altair (im Backend), Vega / Vega-Lite, vega-embed, react-vega |
| Karte | React-Leaflet, OpenStreetMap |
| Backend | FastAPI, Uvicorn, Pandas |

---

## Installation und Start

### Voraussetzungen
- [Anaconda / Miniconda](https://docs.conda.io/) für die Python-Umgebung
- [Node.js](https://nodejs.org/) (inkl. npm) für das Frontend

### 1. Einmalig: Umgebungen einrichten
Im Hauptordner des Repos:
```bash
conda env create -f environment.yml
cd frontend
npm install
```

### 2. Backend starten (Terminal 1)
```bash
conda activate passanten
cd backend
python -m uvicorn main:app --reload
```
Das Backend läuft auf **http://localhost:8000**. Es muss im Ordner `backend` gestartet werden,
weil dort die CSV-Datei liegt. Der erste Start dauert einige Sekunden (Datensatz wird geladen).

### 3. Frontend starten (Terminal 2)
```bash
cd frontend
npm run dev
```
Danach im Browser **http://localhost:5173** öffnen.

> Das Backend erlaubt Anfragen (CORS) nur von den Ports 5173 und 5174. Falls Vite einen anderen
> Port anzeigt, läuft vermutlich noch ein alter Dev-Server – diesen beenden und neu starten.

---

## Endpunkte (Backend)

| Methode & Pfad | Parameter | Rückgabe |
|---|---|---|
| `GET /api/fokus/spec` | – | Vega-Lite-Spec der Heatmap **ohne Daten** (Platzhalter `heatmap`) |
| `GET /api/fokus/data` | – | Aggregierte Daten: Kinderanteil pro Ort, Wochentag und Stunde |
| `GET /api/optionen` | `ort`, `zeitraum` | Liste der wählbaren Zeiträume für das Dropdown |
| `GET /chart` | `ort`, `zeitraum`, `datum` (JJJJ-MM-TT), `anzeige` (`anteil`/`zahlen`), `werte` (mehrfach) | Fertige Vega-Lite-Spec für die Exploration |

Beispiel: http://localhost:8000/chart?ort=Mitte&zeitraum=Woche&datum=2023-05-01&anzeige=zahlen&werte=Kinder&werte=Erwachsene

Die interaktive API-Dokumentation von FastAPI ist unter **http://localhost:8000/docs** erreichbar.

---

## Projektstruktur
```
Projektarbeit_WID/
├── environment.yml            Python-Umgebung "passanten"
├── backend/
│   ├── main.py                FastAPI-App: Daten laden, Endpunkte
│   └── Gesamtdatensatz.csv    Gesamtdatensatz
└── frontend/
    ├── package.json
    └── src/
        ├── App.jsx            Layout: Header, Fokusfrage, Exploration, Footer
        ├── App.css
        ├── api.js             Abfragen für die Fokusfrage
        ├── fokusfrage/        Heatmap (fokusseite, fokusdiagramm), Karte
        └── exploration/       Seitenleiste, Diagramm, explorationseite
```

## Aufteilung
- **Vanessa:** Fokusfrage (Heatmap, Brush, Karte), Fokus-Endpunkte im Backend
- **Jan:** Exploration (Seitenleiste, Diagramm), Exploration-Endpunkte im Backend
