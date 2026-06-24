import type { BuildingResponse, Dossier, DossierRequest } from "../types/dossier";
import { apiFetch, apiPost } from "./client";

export function getBuilding(address: string): Promise<BuildingResponse> {
  return apiFetch<BuildingResponse>(
    `/api/building?address=${encodeURIComponent(address)}`,
  );
}

export function postDossier(payload: DossierRequest): Promise<Dossier> {
  return apiPost<Dossier>("/api/dossier", payload);
}
