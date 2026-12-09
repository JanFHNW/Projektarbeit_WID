import { useEffect, useRef } from "react";
import embed from "vega-embed"; 

export const VegaChart = ({ spec, data, name }) => {
const container = useRef(null);
  const view = useRef(null);        
  const latest = useRef(data);      
  latest.current = data;

  useEffect(() => {
    if (!spec) return;   
    let result;  

    const startSpec = {
      ...spec,
      datasets: { ...spec.datasets, [name]: latest.current ?? [] },
    };

    embed(container.current, startSpec, { actions: false })   // actions: false = kein "..."-Menü
      .then((res) => {
        result = res;
        view.current = res.view;   // View merken, damit Effekt 2 darauf zugreifen kann
      });

      return () => {
      result?.finalize();
      view.current = null;
    };
  }, [spec, name]);


  useEffect(() => {
    if (view.current && data) {
      view.current
        .data(name, data)   // Datensatz "passanten" komplett ersetzen
        .runAsync();        // Vega neu berechnen und zeichnen lassen
    }
  }, [data, name]);

  return <div ref={container} style={{ width: "100%" }} />;
};