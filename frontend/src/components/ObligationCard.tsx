import type { Obligation } from "../types/dossier";

interface ObligationCardProps {
  obligation: Obligation;
}

export default function ObligationCard({ obligation }: ObligationCardProps) {
  const { reference } = obligation;

  return (
    <article className="obligation-card">
      <header>
        <span className="badge">{obligation.domaine}</span>
        <strong>{obligation.titre}</strong>
      </header>
      <p>{obligation.obligation}</p>
      {(reference.texte || reference.article || reference.eli) && (
        <footer>
          <cite>
            {[reference.texte, reference.article].filter(Boolean).join(" — ")}
          </cite>
          {reference.eli && (
            <a href={reference.eli} target="_blank" rel="noopener noreferrer">
              Voir le texte
            </a>
          )}
        </footer>
      )}
    </article>
  );
}
