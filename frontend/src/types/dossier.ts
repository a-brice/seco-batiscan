export interface GeocodeResult {
  address: string;
  easting: number;
  northing: number;
  lon: number;
  lat: number;
  ratio: number | null;
  accuracy: number | null;
  details: Record<string, unknown>;
}

export interface Parcel {
  name: string | null;
  gid: string | null;
  label: string | null;
  textstring: string | null;
  num_cadast: string | null;
  code_secti: string | null;
  code_commu: string | null;
  [key: string]: unknown;
}

export interface BuildingMetrics {
  building_id: string;
  footprint_area_m2: number;
  perimeter_m: number;
  compactness: number;
  height_m: number | null;
  volume_m3: number | null;
  roof_area_m2: number | null;
  estimated_storeys: number | null;
  height_source: string;
}

export interface Reference {
  texte: string | null;
  article: string | null;
  eli: string | null;
}

export interface Obligation {
  id: string;
  domaine: string;
  titre: string;
  obligation: string;
  reference: Reference;
}

export interface RuleContext {
  categorie_hauteur: string | null;
  sous_type: string | null;
  hauteur_m: number | null;
  extinction_automatique: boolean;
  construction_biosourcee: boolean;
  regime_bureaux: boolean;
  regime_residentiel_mixte: boolean;
  nb_unites_exploitation: number | null;
}

export interface Dossier {
  adresse: string;
  lon: number;
  lat: number;
  easting: number;
  northing: number;
  geocode_confiance: string;
  parcelle_pcn: Parcel | null;
  bati3d: BuildingMetrics | null;
  contexte: RuleContext;
  obligations: Obligation[];
  redaction: string | null;
}

export interface DossierRequest {
  address: string;
  regime_bureaux: boolean;
  regime_residentiel_mixte: boolean;
  extinction_automatique: boolean;
  construction_biosourcee: boolean;
  nb_unites_exploitation: number | null;
  generate_llm_report: boolean;
}

export interface BuildingResponse {
  geocode: GeocodeResult;
  parcelle_pcn: Parcel | null;
  bati3d: BuildingMetrics | null;
}
