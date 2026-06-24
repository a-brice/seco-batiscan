import { useState } from "react";
import { apiPostBlob } from "../api/client";

interface ExportButtonProps {
  payload: Record<string, unknown>;
}

export default function ExportButton({ payload }: ExportButtonProps) {
  const [busy, setBusy] = useState(false);

  const handleClick = async () => {
    setBusy(true);
    try {
      const buf = await apiPostBlob("/api/dossier/pdf", payload);
      const blob = new Blob([buf], { type: "application/pdf" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "batiscan_dossier.pdf";
      a.click();
      URL.revokeObjectURL(url);
    } finally {
      setBusy(false);
    }
  };

  return (
    <button className="export-btn" onClick={handleClick} disabled={busy}>
      {busy ? "Génération…" : "Exporter en PDF"}
    </button>
  );
}
