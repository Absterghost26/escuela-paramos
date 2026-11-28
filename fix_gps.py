import os

FILES = {}

FILES["components/MapViewInner.tsx"] = r'''"use client";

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
'''

FILES["components/ObservationForm.tsx"] = r'''"use client";

import { useFormState, useFormStatus } from "react-dom";
import { useState } from "react";
import { Upload, Loader2, AlertCircle, Navigation } from "lucide-react";
import MapView from "./MapView";
import { createObservation, type ObservationState } from "@/app/cuaderno/actions";

const CATEGORIES = [
  { value: "agua", label: "Agua" },
  { value: "flora", label: "Flora" },
  { value: "fauna", label: "Fauna" },
  { value: "clima", label: "Clima" },
  { value: "amenaza", label: "Amenaza" },
  { value: "general", label: "General" },
];

function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <button
      type="submit"
      disabled={pending}
      className="w-full inline-flex items-center justify-center gap-2 px-6 py-3.5 bg-paramo-700 hover:bg-paramo-800 disabled:opacity-60 text-white font-semibold rounded-xl shadow-lg shadow-paramo-700/20 transition-all hover:-translate-y-0.5"
    >
      {pending ? (
        <><Loader2 className="w-4 h-4 animate-spin" /> Guardando...</>
      ) : (
        "Guardar observacion"
      )}
    </button>
  );
}

export function ObservationForm() {
  const [position, setPosition] = useState<[number, number] | null>(null);
  const [recenterKey, setRecenterKey] = useState(0);
  const [locating, setLocating] = useState(false);
  const [locError, setLocError] = useState<string | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  
  const initialState: ObservationState = { error: null };
  const [state, formAction] = useFormState(createObservation, initialState);

  function handleLocate() {
    if (!navigator.geolocation) {
      setLocError("Tu navegador no soporta geolocalizacion.");
      return;
    }
    setLocating(true);
    setLocError(null);
    
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setPosition([pos.coords.latitude, pos.coords.longitude]);
        setRecenterKey((k) => k + 1); // Mueve el mapa a la ubicacion GPS
        setLocating(false);
      },
      (err) => {
        console.error("Error GPS:", err);
        setLocError("No pudimos obtener tu ubicacion exacta. Por favor, arrastra el mapa y toca el lugar exacto manualmente.");
        setLocating(false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  }

  function handlePhoto(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (file) setPreview(URL.createObjectURL(file));
    else setPreview(null);
  }

  return (
    <form action={formAction} className="space-y-6">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
          <span>{state.error}</span>
        </div>
      )}

      <input type="hidden" name="lat" value={position?.[0] ?? ""} />
      <input type="hidden" name="lng" value={position?.[1] ?? ""} />

      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="text-sm font-medium text-mist-700">
            Ubicacion <span className="text-red-500">*</span>
          </label>
          <button
            type="button"
            onClick={handleLocate}
            disabled={locating}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-paramo-700 hover:text-paramo-900 px-3 py-1.5 rounded-lg bg-paramo-50 hover:bg-paramo-100 transition disabled:opacity-50"
          >
            {locating ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Navigation className="w-3.5 h-3.5" />}
            {locating ? "Ubicando..." : "Mi ubicacion"}
          </button>
        </div>

        {locError && (
          <p className="text-xs text-amber-700 mb-2 bg-amber-50 p-2 rounded-lg border border-amber-200">
            {locError}
          </p>
        )}

        <div className="h-80 rounded-xl overflow-hidden border border-mist-200">
          <MapView
            center={position ?? [5.7, -73.0]}
            zoom={position ? 15 : 8}
            selectable
            onSelect={(lat, lng) => setPosition([lat, lng])}
            selectedPosition={position}
            recenterKey={recenterKey}
          />
        </div>
        <p className="mt-2 text-xs text-mist-500">
          {position
            ? `Lat ${position[0].toFixed(5)}, Lng ${position[1].toFixed(5)}`
            : "Arrastra el mapa y toca el punto exacto, o usa 'Mi ubicacion'."}
        </p>
      </div>

      <div>
        <label htmlFor="title" className="block text-sm font-medium text-mist-700 mb-1.5">
          Titulo <span className="text-red-500">*</span>
        </label>
        <input
          id="title"
          name="title"
          required
          placeholder="Ej: Frailejon con hongo en la quebrada"
          className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-paramo-500"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-mist-700 mb-1.5">Categoria</label>
        <div className="flex flex-wrap gap-2">
          {CATEGORIES.map((cat) => (
            <label key={cat.value} className="cursor-pointer">
              <input
                type="radio"
                name="category"
                value={cat.value}
                defaultChecked={cat.value === "general"}
                className="peer sr-only"
              />
              <span className="inline-block px-3 py-1.5 rounded-lg text-sm font-medium bg-mist-100 text-mist-700 peer-checked:bg-paramo-600 peer-checked:text-white transition">
                {cat.label}
              </span>
            </label>
          ))}
        </div>
      </div>

      <div>
        <label htmlFor="description" className="block text-sm font-medium text-mist-700 mb-1.5">
          Descripcion
        </label>
        <textarea
          id="description"
          name="description"
          rows={4}
          placeholder="Describe lo que observaste..."
          className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-paramo-500 resize-none"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-mist-700 mb-1.5">Foto (opcional)</label>
        <label className="flex items-center justify-center gap-2 px-4 py-6 bg-mist-50 border-2 border-dashed border-mist-300 rounded-xl cursor-pointer hover:border-paramo-400 transition">
          <Upload className="w-5 h-5 text-mist-400" />
          <span className="text-sm text-mist-600">
            {preview ? "Cambiar foto" : "Subir una foto"}
          </span>
          <input type="file" name="photo" accept="image/*" onChange={handlePhoto} className="hidden" />
        </label>
        {preview && (
          <img src={preview} alt="Preview" className="mt-3 rounded-xl max-h-64 w-full object-cover" />
        )}
      </div>

      <SubmitButton />
    </form>
  );
}
'''

for path, content in FILES.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")

print("\nListo. GPS corregido. Reinicia el servidor con: rm -rf .next && npm run dev")
