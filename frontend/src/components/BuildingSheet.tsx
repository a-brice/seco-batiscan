import type { BuildingMetrics, Parcel } from "../types/dossier";

interface BuildingSheetProps {
  bati3d: BuildingMetrics | null;
  parcelle: Parcel | null;
}

export default function BuildingSheet({ bati3d, parcelle }: BuildingSheetProps) {
  return (
    <section className="sheet">
      <h2>Profil du bâtiment</h2>

      {parcelle && (
        <div className="sheet-block">
          <h3>Parcelle cadastrale</h3>
          <dl>
            <dt>Section</dt>
            <dd>{parcelle.code_secti ?? "—"}</dd>
            <dt>Commune</dt>
            <dd>{parcelle.code_commu ?? "—"}</dd>
            <dt>Numéro</dt>
            <dd>{parcelle.num_cadast ?? "—"}</dd>
          </dl>
        </div>
      )}

      {bati3d ? (
        <div className="sheet-block">
          <h3>Métriques 3D</h3>
          <dl>
            <dt>ID bâtiment</dt>
            <dd>{bati3d.building_id}</dd>
            <dt>Emprise au sol</dt>
            <dd>{bati3d.footprint_area_m2.toFixed(1)} m²</dd>
            <dt>Périmètre</dt>
            <dd>{bati3d.perimeter_m.toFixed(1)} m</dd>
            <dt>Compacité</dt>
            <dd>{bati3d.compactness.toFixed(3)}</dd>
            <dt>Hauteur</dt>
            <dd>
              {bati3d.height_m != null
                ? `${bati3d.height_m.toFixed(1)} m (${bati3d.height_source})`
                : "—"}
            </dd>
            <dt>Volume</dt>
            <dd>{bati3d.volume_m3 != null ? `${bati3d.volume_m3.toFixed(0)} m³` : "—"}</dd>
            <dt>Toiture (3D)</dt>
            <dd>{bati3d.roof_area_m2 != null ? `${bati3d.roof_area_m2.toFixed(1)} m²` : "—"}</dd>
            <dt>Étages estimés</dt>
            <dd>{bati3d.estimated_storeys ?? "—"}</dd>
          </dl>
        </div>
      ) : (
        <p className="empty">Aucune donnée 3D disponible.</p>
      )}
    </section>
  );
}
