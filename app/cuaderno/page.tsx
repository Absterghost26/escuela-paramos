import Link from "next/link";
import { redirect } from "next/navigation";
import { Plus, MapPin, Camera } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import MapView from "@/components/MapView";

export const metadata = { title: "Cuaderno de Campo - Escuela Comunitaria" };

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
    supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single(),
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
        user={user ? { 
          email: user.email!, 
          fullName: profile?.full_name, 
          region: profile?.region, 
          role: profile?.role, 
          avatarUrl: profile?.avatar_url 
        } : null} 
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
