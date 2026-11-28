import os

FILES = {}

FILES["app/cuaderno/actions.ts"] = r'''"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export type ObservationState = { error: string | null };

export async function createObservation(
  _prev: ObservationState,
  formData: FormData
): Promise<ObservationState> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };

  const title = String(formData.get("title") || "").trim();
  const description = String(formData.get("description") || "").trim();
  const category = String(formData.get("category") || "general");
  const lat = parseFloat(String(formData.get("lat") || ""));
  const lng = parseFloat(String(formData.get("lng") || ""));

  if (!title) return { error: "El titulo es obligatorio." };
  if (Number.isNaN(lat) || Number.isNaN(lng))
    return { error: "Debes seleccionar la ubicacion en el mapa." };

  let photoUrl: string | null = null;
  const photo = formData.get("photo") as File | null;
  if (photo && photo.size > 0) {
    const ext = photo.name.split(".").pop() || "jpg";
    const path = `${user.id}/${Date.now()}.${ext}`;
    const { error: upErr } = await supabase.storage
      .from("observations")
      .upload(path, photo, { cacheControl: "3600", upsert: false });
    if (upErr) return { error: `Error subiendo foto: ${upErr.message}` };
    const { data: { publicUrl } } = supabase.storage
      .from("observations")
      .getPublicUrl(path);
    photoUrl = publicUrl;
  }

  const { error } = await supabase.from("observations").insert({
    user_id: user.id,
    title,
    description: description || null,
    category,
    lat,
    lng,
    photo_url: photoUrl,
  });

  if (error) return { error: error.message };

  revalidatePath("/cuaderno");
  redirect("/cuaderno");
}

export async function deleteObservation(id: string) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };

  const { error } = await supabase
    .from("observations")
    .delete()
    .eq("id", id)
    .eq("user_id", user.id);

  if (error) return { error: error.message };
  revalidatePath("/cuaderno");
  return { error: null };
}
'''

FILES["components/MapViewInner.tsx"] = r'''"use client";

import { useEffect } from "react";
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
};

function ClickHandler({ onSelect }: { onSelect: (lat: number, lng: number) => void }) {
  useMapEvents({
    click(e) {
      onSelect(e.latlng.lat, e.latlng.lng);
    },
  });
  return null;
}

function RecenterMap({ center, zoom }: { center: [number, number]; zoom: number }) {
  const map = useMap();
  useEffect(() => {
    map.setView(center, zoom);
  }, [center, zoom, map]);
  return null;
}

export default function MapViewInner({
  observations = [],
  center = [5.7, -73.0],
  zoom = 8,
  selectable = false,
  onSelect,
  selectedPosition,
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
      <RecenterMap center={center} zoom={zoom} />
    </MapContainer>
  );
}
'''

FILES["components/MapView.tsx"] = r'''"use client";

import dynamic from "next/dynamic";

const MapView = dynamic(() => import("./MapViewInner"), {
  ssr: false,
  loading: () => (
    <div className="h-full w-full bg-mist-100 animate-pulse rounded-xl" />
  ),
});

export default MapView;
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
  const [locating, setLocating] = useState(false);
  const [preview, setPreview] = useState<string | null>(null);
  const initialState: ObservationState = { error: null };
  const [state, formAction] = useFormState(createObservation, initialState);

  function handleLocate() {
    if (!navigator.geolocation) return;
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setPosition([pos.coords.latitude, pos.coords.longitude]);
        setLocating(false);
      },
      () => setLocating(false),
      { enableHighAccuracy: true, timeout: 10000 }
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
        <div className="h-80 rounded-xl overflow-hidden border border-mist-200">
          <MapView
            center={position ?? [5.7, -73.0]}
            zoom={position ? 15 : 8}
            selectable
            onSelect={(lat, lng) => setPosition([lat, lng])}
            selectedPosition={position}
          />
        </div>
        <p className="mt-2 text-xs text-mist-500">
          {position
            ? `Lat ${position[0].toFixed(5)}, Lng ${position[1].toFixed(5)}`
            : "Toca el mapa o usa 'Mi ubicacion' para marcar el punto."}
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

FILES["app/cuaderno/page.tsx"] = r'''import Link from "next/link";
import { redirect } from "next/navigation";
import { Plus, MapPin, Camera } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import MapView from "@/components/MapView";

export const metadata = { title: "Cuaderno de Campo - Escuela de Paramos" };

const CATEGORY_COLORS: Record<string, string> = {
  agua: "bg-cyan-100 text-cyan-700",
  flora: "bg-emerald-100 text-emerald-700",
  fauna: "bg-amber-100 text-amber-700",
  clima: "bg-blue-100 text-blue-700",
  amenaza: "bg-red-100 text-red-700",
  general: "bg-mist-100 text-mist-700",
};

export default async function CuadernoPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: observations }] = await Promise.all([
    supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
    supabase
      .from("observations")
      .select("id, title, description, category, lat, lng, photo_url, observed_at")
      .order("observed_at", { ascending: false })
      .limit(100),
  ]);

  const mapData = (observations || []).map((o) => ({
    id: o.id,
    title: o.title,
    category: o.category || "general",
    lat: o.lat,
    lng: o.lng,
    description: o.description,
  }));

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar
        user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region }}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-6">
          <div>
            <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900">Cuaderno de Campo</h1>
            <p className="mt-2 text-mist-600">Registra y consulta observaciones del paramo.</p>
          </div>
          <Link
            href="/cuaderno/nueva"
            className="inline-flex items-center justify-center gap-2 px-5 py-3 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl shadow-lg shadow-paramo-700/20 transition-all hover:-translate-y-0.5"
          >
            <Plus className="w-4 h-4" /> Nueva observacion
          </Link>
        </div>

        <div className="h-96 rounded-2xl overflow-hidden border border-mist-200 shadow-sm mb-8">
          <MapView observations={mapData} center={[5.7, -73.0]} zoom={7} />
        </div>

        <h2 className="text-lg font-bold text-paramo-900 mb-4">
          Observaciones recientes ({(observations || []).length})
        </h2>

        {(!observations || observations.length === 0) ? (
          <div className="bg-white rounded-2xl border border-dashed border-mist-300 p-12 text-center">
            <MapPin className="w-10 h-10 text-mist-400 mx-auto mb-3" />
            <p className="text-mist-600 mb-4">Aun no hay observaciones registradas.</p>
            <Link
              href="/cuaderno/nueva"
              className="inline-flex items-center gap-2 px-5 py-2.5 bg-paramo-700 text-white rounded-xl font-semibold hover:bg-paramo-800"
            >
              <Plus className="w-4 h-4" /> Crear la primera
            </Link>
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {observations.map((o) => (
              <Link
                key={o.id}
                href={`/cuaderno/${o.id}`}
                className="group bg-white rounded-2xl border border-mist-200 overflow-hidden hover:shadow-xl hover:-translate-y-1 transition-all"
              >
                {o.photo_url ? (
                  <img src={o.photo_url} alt={o.title} className="w-full h-40 object-cover" />
                ) : (
                  <div className="w-full h-40 bg-gradient-to-br from-paramo-100 to-paramo-200 flex items-center justify-center">
                    <Camera className="w-8 h-8 text-paramo-400" />
                  </div>
                )}
                <div className="p-4">
                  <span className={`inline-block text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full ${CATEGORY_COLORS[o.category || "general"] || CATEGORY_COLORS.general}`}>
                    {o.category || "general"}
                  </span>
                  <h3 className="mt-2 font-bold text-paramo-900 line-clamp-1">{o.title}</h3>
                  <p className="mt-1 text-xs text-mist-500 line-clamp-2">{o.description || "Sin descripcion"}</p>
                  <div className="mt-3 flex items-center gap-1 text-xs text-mist-400">
                    <MapPin className="w-3 h-3" />
                    {o.lat.toFixed(4)}, {o.lng.toFixed(4)}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
'''

FILES["app/cuaderno/nueva/page.tsx"] = r'''import Link from "next/link";
import { redirect } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { ObservationForm } from "@/components/ObservationForm";

export default async function NuevaObservacionPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: profile } = await supabase
    .from("profiles")
    .select("full_name, region")
    .eq("id", user.id)
    .single();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar
        user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region }}
      />
      <main className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link
          href="/cuaderno"
          className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6"
        >
          <ArrowLeft className="w-4 h-4" /> Volver al cuaderno
        </Link>
        <div className="bg-white rounded-2xl border border-mist-200 shadow-sm p-6 sm:p-8">
          <h1 className="text-2xl font-bold text-paramo-900 mb-1">Nueva observacion</h1>
          <p className="text-sm text-mist-600 mb-6">
            Registra un hallazgo en campo con su ubicacion y foto.
          </p>
          <ObservationForm />
        </div>
      </main>
    </div>
  );
}
'''

FILES["app/cuaderno/[id]/page.tsx"] = r'''import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { ArrowLeft, MapPin, Calendar } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import MapView from "@/components/MapView";

export default async function ObservationDetailPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: obs }] = await Promise.all([
    supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
    supabase.from("observations").select("*").eq("id", params.id).single(),
  ]);

  if (!obs) notFound();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar
        user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region }}
      />
      <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link
          href="/cuaderno"
          className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6"
        >
          <ArrowLeft className="w-4 h-4" /> Volver al cuaderno
        </Link>

        <article className="bg-white rounded-2xl border border-mist-200 shadow-sm overflow-hidden">
          {obs.photo_url && (
            <img src={obs.photo_url} alt={obs.title} className="w-full max-h-96 object-cover" />
          )}
          <div className="p-6 sm:p-8">
            <span className="inline-block text-[10px] font-semibold uppercase tracking-wider px-2 py-1 rounded-full bg-paramo-100 text-paramo-700 mb-3">
              {obs.category || "general"}
            </span>
            <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900">{obs.title}</h1>
            <div className="mt-3 flex flex-wrap items-center gap-4 text-xs text-mist-500">
              <span className="flex items-center gap-1">
                <MapPin className="w-3.5 h-3.5" /> {obs.lat.toFixed(5)}, {obs.lng.toFixed(5)}
              </span>
              <span className="flex items-center gap-1">
                <Calendar className="w-3.5 h-3.5" />
                {new Date(obs.observed_at).toLocaleDateString("es-CO")}
              </span>
            </div>
            {obs.description && (
              <p className="mt-6 text-mist-700 leading-relaxed whitespace-pre-line">
                {obs.description}
              </p>
            )}
            <div className="mt-6 h-64 rounded-xl overflow-hidden border border-mist-200">
              <MapView
                observations={[{
                  id: obs.id,
                  title: obs.title,
                  category: obs.category || "general",
                  lat: obs.lat,
                  lng: obs.lng,
                  description: obs.description,
                }]}
                center={[obs.lat, obs.lng]}
                zoom={15}
              />
            </div>
          </div>
        </article>
      </main>
    </div>
  );
}
'''

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")

print(f"\nListo. {len(FILES)} archivos del Modulo 3 creados.")
