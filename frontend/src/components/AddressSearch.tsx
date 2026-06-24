import { type FormEvent, useState } from "react";

interface AddressSearchProps {
  onSearch: (address: string) => void;
  loading: boolean;
}

export default function AddressSearch({ onSearch, loading }: AddressSearchProps) {
  const [value, setValue] = useState(
    "10, Rue de Luxembourg, 8077 Bertrange, Luxembourg",
  );

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    if (value.trim()) onSearch(value.trim());
  };

  return (
    <form onSubmit={handleSubmit} className="address-search">
      <label htmlFor="address-input">Adresse du bâtiment</label>
      <div className="address-row">
        <input
          id="address-input"
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder="Entrez une adresse luxembourgeoise…"
          disabled={loading}
        />
        <button type="submit" disabled={loading || !value.trim()}>
          {loading ? "Analyse en cours…" : "Évaluer"}
        </button>
      </div>
    </form>
  );
}
