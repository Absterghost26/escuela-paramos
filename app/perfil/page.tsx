import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { MapPin, BookOpen, MessageSquare, ShieldCheck } from "lucide-react";

export const metadata = { title: "Mi Perfil - Escuela Comunitaria" };

export default async function PerfilPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: posts }, { data: progress }] = await Promise.all([
    supabase.from("profiles").select("*").eq("id", user.id).single(),
    supabase.from("posts").select("*, profiles(full_name)").eq("author_id", user.id).order("created_at", { ascending: false }),
    supabase.from("lesson_progress").select("id").eq("user_id", user.id),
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
      
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="bg-white rounded-3xl p-6 sm:p-8 border border-mist-200 shadow-sm mb-8 relative overflow-hidden">
          <div className="absolute top-0 left-0 right-0 h-32 bg-gradient-to-r from-paramo-600 to-paramo-800" />
          
          <div className="relative mt-12 sm:mt-8 flex flex-col sm:flex-row sm:items-end gap-5">
            <div className="w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-paramo-100 border-4 border-white shadow-lg flex items-center justify-center text-4xl sm:text-5xl font-bold text-paramo-700">
              {profile?.full_name?.[0]?.toUpperCase() || user.email?.[0].toUpperCase()}
            </div>
            <div className="pb-2 flex-1">
              <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900 flex items-center gap-2">
                {profile?.full_name || "Monitor"}
                {profile?.role === 'admin' && (
                  <span className="text-xs font-semibold bg-paramo-100 text-paramo-700 px-2 py-1 rounded-full flex items-center gap-1">
                    <ShieldCheck className="w-3.5 h-3.5" /> Admin
                  </span>
                )}
              </h1>
              <div className="flex flex-wrap items-center gap-3 text-sm text-mist-600 mt-1">
                <span className="flex items-center gap-1"><MapPin className="w-4 h-4" /> {profile?.region || "Sin región"}</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><BookOpen className="w-4 h-4" /> {progress?.length || 0} lecciones completadas</span>
              </div>
            </div>
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          <div className="md:col-span-1">
            <h2 className="text-lg font-bold text-paramo-900 mb-4">Sobre mí</h2>
            <div className="bg-white rounded-2xl p-5 border border-mist-200 text-sm text-mist-600 space-y-4">
              <p><strong>Correo:</strong><br/>{user.email}</p>
              <p><strong>Rol:</strong><br/>{profile?.role === 'admin' ? 'Administrador' : 'Monitor Comunitario'}</p>
              <p><strong>Miembro desde:</strong><br/>{new Date(profile?.created_at || Date.now()).toLocaleDateString('es-CO')}</p>
            </div>
          </div>

          <div className="md:col-span-2">
            <h2 className="text-lg font-bold text-paramo-900 mb-4 flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-paramo-600" /> Mis Publicaciones
            </h2>
            <div className="space-y-4">
              {(!posts || posts.length === 0) ? (
                <div className="bg-white rounded-2xl p-8 border border-dashed border-mist-300 text-center">
                  <p className="text-mist-500">Aún no has hecho publicaciones en la comunidad.</p>
                </div>
              ) : (
                (posts as PostWithAuthor[]).map((post) => (
                  <PostCard key={post.id} post={post} currentUser={user ? { id: user.id, role: profile?.role, avatarUrl: profile?.avatar_url } : null} />
                ))
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
