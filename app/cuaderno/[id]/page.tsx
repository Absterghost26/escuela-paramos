import Link from "next/link";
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
    supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single(),
    supabase.from("observations").select("*").eq("id", params.id).single(),
  ]);

  if (!obs) notFound();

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
