import {
  MapContainer,
  TileLayer,
  GeoJSON,
  Tooltip,
} from "react-leaflet";
import "leaflet/dist/leaflet.css";
import standorte from "./hystreet_locations.json";


export default function Karte() {
  return (
    <MapContainer center={[47.3725, 8.5388]} zoom={15} className="karte">
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution="&copy; OpenStreetMap-Mitwirkende"
      />

      {standorte.features.map((standort) => (
        <GeoJSON key={standort.id} data={standort}>
          <Tooltip direction="center">
            {standort.properties.name}
          </Tooltip>
        </GeoJSON>
      ))}
    </MapContainer>
  );
}