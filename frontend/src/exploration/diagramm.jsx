import { useEffect, useState } from "react";
import { VegaEmbed } from "react-vega";

export default function Diagramm() {
  const [spec, setSpec] = useState(null);

  useEffect(() => {
    fetch("http://localhost:8000/chart")
      .then((r) => r.json())
      .then(setSpec)
      .catch(console.error);
  }, []);

  return (
    <div>
      {spec ? <VegaEmbed spec={spec} /> : "Füre in der Python Konsole des Backends den Befehl 'uvicorn Diagramm:app --reload --port 8000' aus, um das Diagramm zu laden."}
    </div>
  );
}