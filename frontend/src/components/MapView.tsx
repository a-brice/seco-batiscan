import { useEffect } from "react";
import { MapContainer, Marker, Popup, useMap } from "react-leaflet";
import L, { icon, type LatLngExpression } from "leaflet";

const MARKER_ICON = icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl:
    "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

function WmsTileLayer() {
  const map = useMap();

  useEffect(() => {
    const layer = L.tileLayer.wms(
      "https://wms.geoportail.lu/opendata/service",
      {
        layers: "ortho_latest",
        format: "image/png",
        transparent: true,
        attribution: '&copy; <a href="https://www.geoportail.lu/">ACT</a>',
      },
    );
    layer.addTo(map);
    return () => {
      map.removeLayer(layer);
    };
  }, [map]);

  return null;
}

interface MapViewProps {
  lat: number;
  lon: number;
  address: string;
}

export default function MapView({ lat, lon, address }: MapViewProps) {
  const center: LatLngExpression = [lat, lon];

  return (
    <MapContainer
      center={center}
      zoom={17}
      className="map-container"
      scrollWheelZoom={false}
    >
      <WmsTileLayer />
      <Marker position={center} icon={MARKER_ICON}>
        <Popup>{address}</Popup>
      </Marker>
    </MapContainer>
  );
}
