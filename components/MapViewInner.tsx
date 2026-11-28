"use client";

import { useEffect, useRef } from "react";
import {
  MapContainer, TileLayer, Marker, Popup, useMapEvents, useMap,
} from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const defaultIcon = L.icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

L.Marker.prototype.options.icon = defaultIcon;

export type MapObservation = {
  id: string;
  title: string;
  category: string;
  lat: number;
  lng: number;
  description: string | null;
};

type Props = {
  observations?: MapObservation[];
  center?: [number, number];
  zoom?: number;
  selectable?: boolean;
  onSelect?: (lat: number, lng: number) => void;
  selectedPosition?: [number, number] | null;
  recenterKey?: number;
};

function ClickHandler({ onSelect }: { onSelect: (lat: number, lng: number) => void }) {
  useMapEvents({
    click(e) {
      onSelect(e.latlng.lat, e.latlng.lng);
    },
  });
  return null;
}

function RecenterMap({ center, zoom, recenterKey }: { center: [number, number]; zoom: number; recenterKey?: number }) {
  const map = useMap();
  const prevKey = useRef(recenterKey);

  useEffect(() => {
    // Solo mover el mapa si el recenterKey cambia (ej. al usar el GPS), 
    // no cuando el usuario hace clic en el mapa.
    if (recenterKey !== undefined && recenterKey !== prevKey.current) {
      map.setView(center, zoom);
      prevKey.current = recenterKey;
    }
  }, [recenterKey, center, zoom, map]);
  
  return null;
}

export default function MapViewInner({
  observations = [],
  center = [5.7, -73.0],
  zoom = 8,
  selectable = false,
  onSelect,
  selectedPosition,
  recenterKey,
}: Props) {
  return (
    <MapContainer
      center={center}
      zoom={zoom}
      style={{ height: "100%", width: "100%" }}
      scrollWheelZoom
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {observations.map((o) => (
        <Marker key={o.id} position={[o.lat, o.lng]}>
          <Popup>
            <strong>{o.title}</strong>
            <br />
            {o.description ? o.description.slice(0, 100) : ""}
          </Popup>
        </Marker>
      ))}
      {selectedPosition && (
        <Marker position={selectedPosition}>
          <Popup>Tu observacion aqui</Popup>
        </Marker>
      )}
      {selectable && onSelect && <ClickHandler onSelect={onSelect} />}
      <RecenterMap center={center} zoom={zoom} recenterKey={recenterKey} />
    </MapContainer>
  );
}
