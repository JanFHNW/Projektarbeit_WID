import {
  Box,
  FormControl,
  FormLabel,
  RadioGroup,
  FormControlLabel,
  Radio,
} from "@mui/material";



export default function Sidebar() {
  return (
  <div className="aside">
    <aside>
        <Box sx={{ width: 200, p: 2 }}>
          <FormControl component="fieldset">
            <FormLabel component="legend" id="ort-label">
              Ort
            </FormLabel>
            <RadioGroup
              aria-labelledby="ort-label"
              defaultValue="Nord"
              name="ort"
            >
              <FormControlLabel value="Nord" control={<Radio />} label="Nord" />
              <FormControlLabel value="Mitte" control={<Radio />} label="Mitte" />
              <FormControlLabel value="Süd" control={<Radio />} label="Süd" />
            </RadioGroup>
          </FormControl>
          </Box>
        <Box sx={{ width: 200, p: 2 }}>
          <FormControl component="fieldset">
            <FormLabel component="legend" id="zeitraum-label">
              Zeitraum
            </FormLabel>
            <RadioGroup
              aria-labelledby="zeitraum-label"
              defaultValue="Tag"
              name="zeitraum"
            >
              <FormControlLabel value="Tag" control={<Radio />} label="Tag" />
              <FormControlLabel value="Woche" control={<Radio />} label="Woche" />
              <FormControlLabel value="Monat" control={<Radio />} label="Monat" />
              <FormControlLabel value="Jahr" control={<Radio />} label="Jahr" />
            </RadioGroup>
          </FormControl>
          </Box>
        <Box sx={{ width: 200, p: 2 }}>
          <FormControl component="fieldset">
            <FormLabel component="legend" id="datensatz-label">
              Datensatz
            </FormLabel>
            <RadioGroup
              aria-labelledby="datensatz-label"
              defaultValue="Anteil Kinder"
              name="datensatz"
            >
              <FormControlLabel value="Anteil Kinder" control={<Radio />} label="Anteil Kinder" />
              <FormControlLabel value="Insgesamt" control={<Radio />} label="Insgesamt" />
              <FormControlLabel value="Erwachsene" control={<Radio />} label="Erwachsene" />
              <FormControlLabel value="Kinder" control={<Radio />} label="Kinder" />
            </RadioGroup>

          </FormControl>
        </Box>
      </aside>
  </div>
  );
}
