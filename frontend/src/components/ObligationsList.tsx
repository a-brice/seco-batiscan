import type { Obligation, RuleContext } from "../types/dossier";
import ObligationCard from "./ObligationCard";

interface ObligationsListProps {
  obligations: Obligation[];
  contexte: RuleContext;
}

export default function ObligationsList({ obligations, contexte }: ObligationsListProps) {
  if (obligations.length === 0) {
    return (
      <section className="obligations">
        <h2>Obligations applicables</h2>
        <p className="empty">Aucune obligation ne s'applique selon les critères saisis.</p>
      </section>
    );
  }

  return (
    <section className="obligations">
      <h2>Obligations applicables ({obligations.length})</h2>

      <details className="context-details">
        <summary>Contexte d'évaluation</summary>
        <table>
          <tbody>
            <tr><td>Catégorie hauteur</td><td>{contexte.categorie_hauteur ?? "—"}</td></tr>
            <tr><td>Sous-type</td><td>{contexte.sous_type ?? "—"}</td></tr>
            <tr><td>Hauteur</td><td>{contexte.hauteur_m != null ? `${contexte.hauteur_m} m` : "—"}</td></tr>
            <tr><td>Extinction automatique</td><td>{contexte.extinction_automatique ? "Oui" : "Non"}</td></tr>
            <tr><td>Construction biosourcée</td><td>{contexte.construction_biosourcee ? "Oui" : "Non"}</td></tr>
            <tr><td>Régime bureaux</td><td>{contexte.regime_bureaux ? "Oui" : "Non"}</td></tr>
            <tr><td>Régime résidentiel mixte</td><td>{contexte.regime_residentiel_mixte ? "Oui" : "Non"}</td></tr>
            <tr><td>Unités d'exploitation</td><td>{contexte.nb_unites_exploitation ?? "—"}</td></tr>
          </tbody>
        </table>
      </details>

      {obligations.map((o) => (
        <ObligationCard key={o.id} obligation={o} />
      ))}
    </section>
  );
}
