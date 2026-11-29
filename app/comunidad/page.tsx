import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostForm } from "@/components/PostForm";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { MessageSquare, ShieldAlert, Info, LogIn, UserPlus } from "lucide-react";
import { cn } from "@/lib/utils";

export default async function ComunidadPage({ searchParams }: { searchParams: { tab?: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  
  let profile = null;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single();
    profile = data;
  }
  
  const activeTab = searchParams.tab || "general";

  // Construir la consulta dependiendo de la pestaña
  let query = supabase.from("posts").select("*, profiles(full_name)").eq("status", "active").order("created_at", { ascending: false });
  
  if (activeTab === "general") {
    query = query.neq("type", "report"); // Feed general (posts y observaciones)
  } else {
    query = query.eq("type", "report"); // Solo denuncias
  }

  const { data: posts } = await query;
  const { data: alerts } = await supabase.from("alerts").select("*").order("created_at", { ascending: false }).limit(3);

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
      
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-6">
          <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900">Comunidad</h1>
          <p className="mt-2 text-mist-600">Mantente al día con las publicaciones y denuncias.</p>
        </div>

        {/* Pestañas */}
        <div className="flex border-b border-mist-200 mb-8 overflow-x-auto">
          <Link 
            href="/comunidad?tab=general"
            className={cn("px-6 py-3 text-sm font-bold border-b-2 whitespace-nowrap transition-colors", activeTab === "general" ? "border-paramo-600 text-paramo-700" : "border-transparent text-mist-500 hover:text-mist-700")}
          >
            <MessageSquare className="w-4 h-4 inline-block mr-2 mb-0.5" /> Foro General
          </Link>
          <Link 
            href="/comunidad?tab=denuncias"
            className={cn("px-6 py-3 text-sm font-bold border-b-2 whitespace-nowrap transition-colors", activeTab === "denuncias" ? "border-red-600 text-red-700" : "border-transparent text-mist-500 hover:text-mist-700")}
          >
            <ShieldAlert className="w-4 h-4 inline-block mr-2 mb-0.5" /> Denuncias Públicas
          </Link>
        </div>

        {alerts && alerts.length > 0 && activeTab === "general" && (
          <div className="mb-8 space-y-3">
            <h2 className="text-lg font-bold text-paramo-900 mb-3">Centro de Alertas</h2>
            {alerts.map(alert => (
              <div key={alert.id} className={`flex items-start gap-4 p-4 rounded-xl border ${alert.severity === 'critical' ? 'bg-red-50 border-red-200 text-red-800' : 'bg-amber-50 border-amber-200 text-amber-800'}`}>
                <Info className="w-5 h-5 mt-0.5 shrink-0" />
                <div>
                  <h3 className="font-bold">{alert.title}</h3>
                  <p className="text-sm mt-0.5">{alert.message}</p>
                </div>
              </div>
            ))}
          </div>
        )}

        <div className="grid md:grid-cols-3 gap-8">
          <div className="md:col-span-1">
            <div className="bg-white rounded-2xl p-6 border border-mist-200 shadow-sm sticky top-24">
              <h2 className="text-lg font-bold text-paramo-900 mb-4">
                {activeTab === "general" ? "Nueva publicación" : "Hacer una denuncia"}
              </h2>
              
              {user ? (
                activeTab === "general" ? (
                  <PostForm />
                ) : (
                  <div className="text-center py-6">
                    <p className="text-sm text-mist-600 mb-4">Las denuncias se crean en un formulario seguro y privado.</p>
                    <Link href="/comunidad/denunciar" className="inline-flex items-center justify-center gap-2 w-full px-4 py-2.5 bg-red-600 text-white font-semibold rounded-lg hover:bg-red-700 transition">
                      <ShieldAlert className="w-4 h-4" /> Ir al formulario
                    </Link>
                  </div>
                )
              ) : (
                <div className="text-center py-6">
                  <p className="text-sm text-mist-600 mb-4">Inicia sesión para participar.</p>
                  <Link href={`/login?redirectTo=/comunidad?tab=${activeTab}`} className="inline-flex items-center justify-center gap-2 w-full px-4 py-2.5 bg-paramo-700 text-white font-semibold rounded-lg hover:bg-paramo-800 transition">
                    <LogIn className="w-4 h-4" /> Iniciar Sesión
                  </Link>
                </div>
              )}
            </div>
          </div>
          
          <div className="md:col-span-2 space-y-4">
            {(!posts || posts.length === 0) ? (
              <div className="p-10 text-center bg-white rounded-2xl border border-dashed border-mist-300">
                <MessageSquare className="w-10 h-10 text-mist-400 mx-auto mb-3" />
                <p className="text-mist-600">Aun no hay publicaciones en esta sección.</p>
              </div>
            ) : (
              (posts as PostWithAuthor[]).map((post) => (
                <PostCard key={post.id} post={post} currentUser={user ? { id: user.id, role: profile?.role, avatarUrl: profile?.avatar_url } : null} />
              ))
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
