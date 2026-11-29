import Link from "next/link";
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
    .select("full_name, region, role, avatar_url")
    .eq("id", user.id)
    .single();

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
