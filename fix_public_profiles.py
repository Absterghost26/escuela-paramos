import os

FILES = {}

# 1. PostCard actualizado con lógica de anonimato y enlaces
FILES["components/PostCard.tsx"] = r'''import Link from "next/link";
import { User, ShieldAlert } from "lucide-react";

export type PostWithAuthor = {
  id: string;
  title: string;
  content: string;
  created_at: string;
  is_anonymous: boolean;
  author_id: string;
  profiles: { full_name: string | null } | null;
};

export function PostCard({ 
  post, 
  currentUser 
}: { 
  post: PostWithAuthor; 
  currentUser: { id: string; role?: string } | null 
}) {
  const isRealAuthor = currentUser?.id === post.author_id;
  const isAdmin = currentUser?.role === 'admin';
  const showAuthor = !post.is_anonymous || isRealAuthor || isAdmin;
  
  const authorName = showAuthor ? (post.profiles?.full_name || "Monitor Comunitario") : "Denuncia Anónima";

  return (
    <div className="bg-white rounded-2xl p-5 sm:p-6 border border-mist-200 hover:border-paramo-400 hover:shadow-md transition group relative">
      {post.is_anonymous && (
        <div className="absolute top-5 right-5 text-amber-600 bg-amber-50 p-1.5 rounded-full" title="Denuncia Anónima">
          <ShieldAlert className="w-4 h-4" />
        </div>
      )}
      
      <Link href={`/comunidad/${post.id}`} className="block pr-8">
        <h3 className="text-lg sm:text-xl font-bold text-paramo-900 group-hover:text-paramo-700 line-clamp-2">
          {post.title}
        </h3>
        <p className="mt-2 text-sm text-mist-600 line-clamp-3">
          {post.content}
        </p>
      </Link>

      <div className="mt-4 flex items-center gap-2 text-xs text-mist-500">
        <User className="w-3.5 h-3.5" />
        {showAuthor ? (
          <Link href={`/perfil/${post.author_id}`} className="font-medium text-paramo-800 hover:underline hover:text-paramo-600">
            {authorName}
          </Link>
        ) : (
          <span className="font-medium text-mist-500 italic">
            {authorName}
          </span>
        )}
        <span>•</span>
        <span>{new Date(post.created_at).toLocaleDateString('es-CO', { day: 'numeric', month: 'short', year: 'numeric' })}</span>
      </div>
    </div>
  );
}
'''

# 2. Página de Perfil Público (Ver el perfil de otros)
FILES["app/perfil/[id]/page.tsx"] = r'''import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { MapPin, BookOpen, MessageSquare, ShieldCheck } from "lucide-react";

export default async function PublicProfilePage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();

  // Obtener el perfil que se está visitando
  const { data: profile } = await supabase.from("profiles").select("*").eq("id", params.id).single();
  if (!profile) notFound();

  // Obtener mis datos (para saber si soy admin o el mismo usuario)
  let myProfile = null;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region, role").eq("id", user.id).single();
    myProfile = data;
  }

  const isMe = user?.id === params.id;
  const isAdmin = myProfile?.role === 'admin';

  // Obtener publicaciones del perfil visitado
  let postsQuery = supabase
    .from("posts")
    .select("*, profiles(full_name)")
    .eq("author_id", params.id)
    .order("created_at", { ascending: false });

  // Lógica de privacidad: Si no soy yo ni soy admin, filtro las anónimas
  if (!isMe && !isAdmin) {
    postsQuery = postsQuery.eq("is_anonymous", false);
  }

  const [{ data: posts }, { data: progress }] = await Promise.all([
    postsQuery,
    supabase.from("lesson_progress").select("id").eq("user_id", params.id),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={user ? { email: user.email!, fullName: myProfile?.full_name, region: myProfile?.region } : null} />
      
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        {/* Cabecera del Perfil */}
        <div className="bg-white rounded-3xl p-6 sm:p-8 border border-mist-200 shadow-sm mb-8 relative overflow-hidden">
          <div className="absolute top-0 left-0 right-0 h-32 bg-gradient-to-r from-paramo-600 to-paramo-800" />
          
          <div className="relative mt-12 sm:mt-8 flex flex-col sm:flex-row sm:items-end gap-5">
            <div className="w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-paramo-100 border-4 border-white shadow-lg flex items-center justify-center text-4xl sm:text-5xl font-bold text-paramo-700">
              {profile.full_name?.[0]?.toUpperCase()}
            </div>
            <div className="pb-2 flex-1">
              <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900 flex items-center gap-2">
                {profile.full_name || "Monitor"}
                {profile.role === 'admin' && (
                  <span className="text-xs font-semibold bg-paramo-100 text-paramo-700 px-2 py-1 rounded-full flex items-center gap-1">
                    <ShieldCheck className="w-3.5 h-3.5" /> Admin
                  </span>
                )}
              </h1>
              <div className="flex flex-wrap items-center gap-3 text-sm text-mist-600 mt-1">
                <span className="flex items-center gap-1"><MapPin className="w-4 h-4" /> {profile.region || "Sin región"}</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><BookOpen className="w-4 h-4" /> {progress?.length || 0} lecciones completadas</span>
              </div>
            </div>
          </div>
        </div>

        {/* Publicaciones */}
        <div>
          <h2 className="text-lg font-bold text-paramo-900 mb-4 flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-paramo-600" /> Publicaciones de {profile.full_name?.split(' ')[0]}
          </h2>
          <div className="space-y-4">
            {(!posts || posts.length === 0) ? (
              <div className="bg-white rounded-2xl p-8 border border-dashed border-mist-300 text-center">
                <p className="text-mist-500">Este usuario aún no tiene publicaciones visibles.</p>
              </div>
            ) : (
              (posts as PostWithAuthor[]).map((post) => (
                <PostCard key={post.id} post={post} currentUser={user ? { id: user.id, role: myProfile?.role } : null} />
              ))
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
'''

# 3. Actualizar Mi Perfil para usar la nueva PostCard
FILES["app/perfil/page.tsx"] = r'''import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { MapPin, BookOpen, MessageSquare, ShieldCheck } from "lucide-react";

export const metadata = { title: "Mi Perfil - Escuela de Paramos" };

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
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region }} />
      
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
                  <PostCard key={post.id} post={post} currentUser={user ? { id: user.id, role: profile?.role } : null} />
                ))
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
'''

# 4. Actualizar la página de Comunidad para pasar el currentUser a PostCard
FILES["app/comunidad/page.tsx"] = r'''import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostForm } from "@/components/PostForm";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { MessageSquare, AlertTriangle, ShieldAlert, Info, LogIn } from "lucide-react";

const ALERT_STYLES: Record<string, any> = {
  critical: { bg: "bg-red-50", border: "border-red-200", text: "text-red-800", icon: ShieldAlert, iconColor: "text-red-600" },
  warning: { bg: "bg-amber-50", border: "border-amber-200", text: "text-amber-800", icon: AlertTriangle, iconColor: "text-amber-600" },
  info: { bg: "bg-blue-50", border: "border-blue-200", text: "text-blue-800", icon: Info, iconColor: "text-blue-600" },
};

export default async function ComunidadPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  
  let profile = null;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region, role").eq("id", user.id).single();
    profile = data;
  }
  
  const [{ data: posts }, { data: alerts }] = await Promise.all([
    supabase.from("posts").select("*, profiles(full_name)").order("created_at", { ascending: false }),
    supabase.from("alerts").select("*").order("created_at", { ascending: false }).limit(3),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={user ? { email: user.email!, fullName: profile?.full_name, region: profile?.region } : null} />
      
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-8">
          <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900">Comunidad</h1>
          <p className="mt-2 text-mist-600">Comparte saberes, coordina acciones y mantente alerta.</p>
        </div>

        {alerts && alerts.length > 0 && (
          <div className="mb-8 space-y-3">
            <h2 className="text-lg font-bold text-paramo-900 mb-3">Centro de Alertas</h2>
            {alerts.map(alert => {
              const style = ALERT_STYLES[alert.severity] || ALERT_STYLES.info;
              const Icon = style.icon;
              return (
                <div key={alert.id} className={`flex items-start gap-4 p-4 rounded-xl border ${style.bg} ${style.border} ${style.text}`}>
                  <Icon className={`w-5 h-5 mt-0.5 shrink-0 ${style.iconColor}`} />
                  <div>
                    <h3 className="font-bold">{alert.title}</h3>
                    <p className="text-sm mt-0.5">{alert.message}</p>
                    <span className="text-xs opacity-70 mt-1 block">{new Date(alert.created_at).toLocaleString('es-CO')}</span>
                  </div>
                </div>
              );
            })}
          </div>
        )}

        <div className="grid md:grid-cols-3 gap-8">
          <div className="md:col-span-1">
            <div className="bg-white rounded-2xl p-6 border border-mist-200 shadow-sm sticky top-24">
              <h2 className="text-lg font-bold text-paramo-900 mb-4">Nueva publicación</h2>
              {user ? (
                <PostForm />
              ) : (
                <div className="text-center py-6">
                  <p className="text-sm text-mist-600 mb-4">Debes iniciar sesión para publicar.</p>
                  <Link href="/login" className="inline-flex items-center justify-center gap-2 w-full px-4 py-2.5 bg-paramo-700 text-white font-semibold rounded-lg hover:bg-paramo-800 transition">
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
                <p className="text-mist-600">Aun no hay conversaciones.</p>
              </div>
            ) : (
              (posts as PostWithAuthor[]).map((post) => (
                <PostCard key={post.id} post={post} currentUser={user ? { id: user.id, role: profile?.role } : null} />
              ))
            )}
          </div>
        </div>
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

print("\nListo. Lógica de perfiles públicos y anonimato instalada.")
