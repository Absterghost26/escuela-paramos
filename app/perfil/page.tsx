import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { AvatarUpload } from "@/components/AvatarUpload";
import { MapPin, BookOpen, MessageSquare, Users } from "lucide-react";

export default async function PerfilPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: posts }, { data: progress }, { data: followers }] = await Promise.all([
    supabase.from("profiles").select("*").eq("id", user.id).single(),
    supabase.from("posts").select("*, profiles(full_name)").eq("author_id", user.id).order("created_at", { ascending: false }),
    supabase.from("lesson_progress").select("id").eq("user_id", user.id),
    supabase.from("follows").select("follower_id").eq("following_id", user.id),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region, role: profile?.role, avatarUrl: profile?.avatar_url }} />
      
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="bg-white rounded-3xl p-6 sm:p-8 border border-mist-200 shadow-sm mb-8 relative overflow-hidden">
          <div className="absolute top-0 left-0 right-0 h-32 bg-gradient-to-r from-paramo-600 to-paramo-800" />
          
          <div className="relative mt-12 sm:mt-8 flex flex-col sm:flex-row sm:items-end gap-5">
            <AvatarUpload userId={user.id} currentUrl={profile?.avatar_url} fallbackText={profile?.full_name?.[0]?.toUpperCase() || user.email?.[0].toUpperCase()} />
            <div className="pb-2 flex-1">
              <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900">{profile?.full_name || "Monitor"}</h1>
              <div className="flex flex-wrap items-center gap-3 text-sm text-mist-600 mt-1">
                <span className="flex items-center gap-1"><MapPin className="w-4 h-4" /> {profile?.region || "Sin región"}</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><BookOpen className="w-4 h-4" /> {progress?.length || 0} lecciones</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><Users className="w-4 h-4" /> {followers?.length || 0} seguidores</span>
              </div>
            </div>
          </div>
        </div>

        <div className="grid md:grid-cols-3 gap-8">
          <div className="md:col-span-1">
            <h2 className="text-lg font-bold text-paramo-900 mb-4">Mis Publicaciones</h2>
            <div className="bg-white rounded-2xl p-5 border border-mist-200 text-sm text-mist-600 space-y-3">
              <p><strong>Correo:</strong><br/>{user.email}</p>
              <p><strong>Celular:</strong><br/>{profile?.phone || "No registrado"}</p>
              <p><strong>Rol:</strong><br/>{profile?.role === 'admin' ? 'Administrador' : 'Monitor Comunitario'}</p>
            </div>
          </div>

          <div className="md:col-span-2">
            <div className="space-y-4">
              {(!posts || posts.length === 0) ? (
                <div className="bg-white rounded-2xl p-8 border border-dashed border-mist-300 text-center">
                  <p className="text-mist-500">Aún no has hecho publicaciones.</p>
                </div>
              ) : (
                (posts as PostWithAuthor[]).map((post) => (
                  <PostCard key={post.id} post={post} currentUser={{ id: user.id, role: profile?.role, avatarUrl: profile?.avatar_url }} />
                ))
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
