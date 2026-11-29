import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { SensorDashboard } from "@/components/SensorDashboard";

export const metadata = { title: "Sensores - Escuela Comunitaria" };

export default async function SensoresPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: sensors }] = await Promise.all([
    supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single(),
    supabase.from("sensors").select("*").limit(1).single(),
  ]);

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
        <div className="mb-8">
          <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900">Panel de Sensores</h1>
          <p className="mt-2 text-mist-600">
            Lecturas en tiempo real desde las estaciones de monitoreo en campo.
          </p>
        </div>
        
        {sensors ? (
          <SensorDashboard sensor={sensors} />
        ) : (
          <div className="p-10 text-center bg-white rounded-2xl border border-mist-200">
            No hay sensores registrados.
          </div>
        )}
      </main>
    </div>
  );
}
