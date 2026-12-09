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
      {spec ? <VegaEmbed spec={spec} /> : "Hier sollte ein Digramm sein"}
    </div>
  );
}