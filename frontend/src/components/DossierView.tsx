interface DossierViewProps {
  redaction: string | null;
}

export default function DossierView({ redaction }: DossierViewProps) {
  if (!redaction) return null;

  return (
    <section className="dossier-view">
      <h2>Synthèse</h2>
      <div className="prose">{redaction}</div>
    </section>
  );
}
