import { useCallback, useState } from "react";
import type { DossierRequest } from "../types/dossier";
import { useDossier } from "../hooks/useDossier";
import AddressSearch from "../components/AddressSearch";
import MapView from "../components/MapView";
import BuildingSheet from "../components/BuildingSheet";
import ObligationsList from "../components/ObligationsList";
import DossierView from "../components/DossierView";
import ExportButton from "../components/ExportButton";

export default function Home() {
  const { loading, error, data, search } = useDossier();
  const [regimeBureaux, setRegimeBureaux] = useState(false);
  const [regimeResidentielMixte, setRegimeResidentielMixte] = useState(false);
  const [extinctionAuto, setExtinctionAuto] = useState(false);
  const [constructionBio, setConstructionBio] = useState(false);
  const [llmReport, setLlmReport] = useState(false);

  const handleSearch = useCallback(
    (address: string) => {
      const req: DossierRequest = {
        address,
        regime_bureaux: regimeBureaux,
        regime_residentiel_mixte: regimeResidentielMixte,
        extinction_automatique: extinctionAuto,
        construction_biosourcee: constructionBio,
        nb_unites_exploitation: null,
        generate_llm_report: llmReport,
      };
      search(req);
    },
    [search, regimeBureaux, regimeResidentielMixte, extinctionAuto, constructionBio, llmReport],
  );

  return (
    <div className="home">
      <header>
        <h1>BâtiScan LU</h1>
        <p className="subtitle">Pré-évaluation réglementaire de bâtiment</p>
      </header>
      <p className="address-warning">⚠ Les adresses sont limitées à la commune de Bertrange pour cette v1</p>

      <AddressSearch onSearch={handleSearch} loading={loading} />

      <details className="options-details">
        <summary>Options d'usage du bâtiment</summary>
        <fieldset>
          <label>
            <input type="checkbox" checked={regimeBureaux} onChange={(e) => setRegimeBureaux(e.target.checked)} />
            {" "}Régime bureaux
          </label>
          <label>
            <input type="checkbox" checked={regimeResidentielMixte} onChange={(e) => setRegimeResidentielMixte(e.target.checked)} />
            {" "}Résidentiel mixte
          </label>
          <label>
            <input type="checkbox" checked={extinctionAuto} onChange={(e) => setExtinctionAuto(e.target.checked)} />
            {" "}Extinction automatique
          </label>
          <label>
            <input type="checkbox" checked={constructionBio} onChange={(e) => setConstructionBio(e.target.checked)} />
            {" "}Construction biosourcée
          </label>
        </fieldset>
      </details>

      <div className="llm-toggle">
        <label className="switch-row">
          <input
            type="checkbox"
            checked={llmReport}
            onChange={(e) => setLlmReport(e.target.checked)}
          />
          <span className="switch-label">Générer le rapport de synthèse (LLM)</span>
        </label>
        {llmReport && (
          <p className="llm-warning">
            ⏱ Le rapport peut prendre jusqu'à 5 minutes à générer.
          </p>
        )}
      </div>

      {error && <div className="error-banner">{error}</div>}

      {data && (
        <div className="results">
          <div className="results-grid">
            <MapView lat={data.lat} lon={data.lon} address={data.adresse} />
            <BuildingSheet bati3d={data.bati3d} parcelle={data.parcelle_pcn} />
          </div>

          <DossierView redaction={data.redaction} />

          <ObligationsList
            obligations={data.obligations}
            contexte={data.contexte}
          />

          <div className="actions">
            <ExportButton
              payload={{
                address: data.adresse,
                regime_bureaux: regimeBureaux,
                regime_residentiel_mixte: regimeResidentielMixte,
                extinction_automatique: extinctionAuto,
                construction_biosourcee: constructionBio,
                nb_unites_exploitation: null,
                generate_llm_report: llmReport,
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
