import { useState } from "react";
import type { Dossier, DossierRequest } from "../types/dossier";
import { postDossier } from "../api/dossier";

export interface DossierState {
  loading: boolean;
  error: string | null;
  data: Dossier | null;
}

export function useDossier() {
  const [state, setState] = useState<DossierState>({
    loading: false,
    error: null,
    data: null,
  });

  const search = async (req: DossierRequest) => {
    setState({ loading: true, error: null, data: null });
    try {
      const dossier = await postDossier(req);
      setState({ loading: false, error: null, data: dossier });
    } catch (e: unknown) {
      const message = e instanceof Error ? e.message : "Erreur inconnue";
      setState({ loading: false, error: message, data: null });
    }
  };

  const reset = () => setState({ loading: false, error: null, data: null });

  return { ...state, search, reset } as const;
}
