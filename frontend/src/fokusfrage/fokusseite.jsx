import Karte from "./karte";

export default function FokusSeite() {
  return(
    <section className="box fokus-layout">
        
      <div className="fokus-inhalt">
        <h2>Wann ist der Kinderanteil an der Bahnhofstrasse am grössten?</h2>
        <p>Hier kommen Filter, Diagramm und Antwort hin.</p>
      </div>

      <div className="fokus-karte">
        <Karte/>
      </div>
    </section>

  )}
  