// Sidebar: Radio-Buttons, Dropdown und Checkboxen
import {
  Box, FormControl, FormLabel, RadioGroup, FormControlLabel,
  Radio, TextField, FormGroup, Checkbox,
} from "@mui/material";

// Wiederverwendbare Radio-Gruppe; optionen = Liste von [wert, beschriftung]
function Auswahl({ titel, name, optionen, wert, setWert }) {
  return (
    <Box sx={{ p: 2 }}>
      <FormControl component="fieldset">
        <FormLabel component="legend" id={`${name}-label`}>{titel}</FormLabel>
        <RadioGroup aria-labelledby={`${name}-label`} name={name}
          value={wert} onChange={(e) => setWert(e.target.value)}>
          {optionen.map(([w, text]) => (
            <FormControlLabel key={w} value={w} control={<Radio />} label={text} />
          ))}
        </RadioGroup>
      </FormControl>
    </Box>
  );
}

// macht aus ["a", "b"] die Form [["a","a"], ["b","b"]]
const gleich = (liste) => liste.map((x) => [x, x]);

export default function Sidebar({
  ort, setOrt, zeitraum, setZeitraum, datum, setDatum, optionen,
  anzeige, setAnzeige, werte, setWerte,
}) {
  const alle = ["Insgesamt", "Erwachsene", "Kinder"];

  // Haken setzen oder entfernen (Reihenfolge bleibt gleich)
  const umschalten = (name) =>
    setWerte(alle.filter((w) => (w === name ? !werte.includes(w) : werte.includes(w))));

  return (
    <aside className="aside" style={{ width: 240 }}>
      <Auswahl titel="Ort" name="ort" wert={ort} setWert={setOrt}
        optionen={gleich(["Nord", "Mitte", "Süd", "Lintheschergasse"])} />

      <Auswahl titel="Zeitraum" name="zeitraum" wert={zeitraum} setWert={setZeitraum}
        optionen={gleich(["Tag", "Woche", "Monat", "Jahr"])} />

      {/* Dropdown; native = Browser-Liste, bleibt auch bei vielen Tagen schnell */}
      <Box sx={{ px: 2 }}>
        <TextField select fullWidth size="small" label={`${zeitraum} wählen`}
          value={datum} onChange={(e) => setDatum(e.target.value)}
          slotProps={{ select: { native: true }, inputLabel: { shrink: true } }}>
          {optionen.map((o) => (
            <option key={o.wert} value={o.wert}>{o.label}</option>
          ))}
        </TextField>
      </Box>

      <Auswahl titel="Darstellung" name="anzeige" wert={anzeige} setWert={setAnzeige}
        optionen={[["anteil", "Anteil Kinder (%)"], ["zahlen", "Absolute Zahlen"]]} />

      {/* Checkboxen nur bei absoluten Zahlen; mehrere gleichzeitig möglich */}
      {anzeige === "zahlen" && (
        <Box sx={{ px: 2 }}>
          <FormGroup>
            {alle.map((name) => (
              <FormControlLabel key={name} label={name}
                control={<Checkbox checked={werte.includes(name)}
                  onChange={() => umschalten(name)} />} />
            ))}
          </FormGroup>
        </Box>
      )}
    </aside>
  );
}