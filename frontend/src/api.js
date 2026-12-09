// Basis-URL des Backends (FastAPI mit uvicorn auf Port 8000)
const API = "http://localhost:8000/api";

// Spec der Heatmap (wie das Diagramm aussieht)
export function ladeFokusSpec() {
  return fetch(`${API}/fokus/spec`).then((res) => res.json());
}

// Daten der Heatmap (was dargestellt wird)
export function ladeFokusDaten() {
  return fetch(`${API}/fokus/data`).then((res) => res.json());
}