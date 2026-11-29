import os

FILES = {}

FILES["app/comunidad/actions.ts"] = r'''"use server";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export type ActionState = { error: string | null };

export async function createPost(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  
  const title = String(formData.get("title"));
  const content = String(formData.get("content"));
  
  const { data: post, error } = await supabase.from("posts").insert({ 
    author_id: user.id, title, content, type: 'post'
  }).select("id").single();
  
  if (error) return { error: error.message };
  revalidatePath("/comunidad");
  redirect(`/comunidad/${post.id}`);
}

export async function createReport(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  
  const title = String(formData.get("title"));
  const content = String(formData.get("content"));
  const isAnonymous = formData.get("is_anonymous") === "on";
  const contactPhone = String(formData.get("contact_phone") || "");
  const acceptWarning = formData.get("accept_warning") === "on";

  if (!contactPhone || !acceptWarning) return { error: "Debes dejar un celular y aceptar el aviso legal." };

  let attachmentUrl = null;
  const file = formData.get("attachment") as File | null;
  if (file && file.size > 0) {
    const ext = file.name.split(".").pop() || "jpg";
    const path = `${user.id}/${Date.now()}.${ext}`;
    const { error: upErr } = await supabase.storage.from("reports").upload(path, file);
    if (upErr) return { error: `Error subiendo archivo: ${upErr.message}` };
    const { data: { publicUrl } } = supabase.storage.from("reports").getPublicUrl(path);
    attachmentUrl = publicUrl;
  }
  
  const { data: post, error } = await supabase.from("posts").insert({ 
    author_id: user.id, title, content, type: 'report', is_report: true, is_anonymous: isAnonymous, attachment_url: attachmentUrl
  }).select("id").single();
  
  if (error) return { error: error.message };

  if (post) {
    const { error: phoneErr } = await supabase.from("post_reports").insert({ post_id: post.id, contact_phone: contactPhone });
    if (phoneErr) {
      await supabase.from("posts").delete().eq("id", post.id);
      return { error: "Error de seguridad al guardar el celular." };
    }
    await supabase.from("admin_notifications").insert({ post_id: post.id });
  }
  
  revalidatePath("/comunidad");
  revalidatePath("/admin/denuncias");
  redirect(`/comunidad/${post.id}`);
}

export async function createComment(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  
  const postId = String(formData.get("postId"));
  const content = String(formData.get("content"));
  
  const { error } = await supabase.from("comments").insert({ post_id: postId, author_id: user.id, content });
  if (error) return { error: error.message };
  
  revalidatePath(`/comunidad/${postId}`);
  return { error: null };
}

export async function removePost(postId: string) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  const { data: profile } = await supabase.from("profiles").select("role").eq("id", user.id).single();
  if (profile?.role !== 'admin') return { error: "No autorizado" };

  const { error } = await supabase.from("posts").update({ status: 'removed' }).eq("id", postId);
  if (error) return { error: error.message };

  await supabase.from("admin_notifications").update({ is_read: true }).eq("post_id", postId);
  revalidatePath("/comunidad");
  revalidatePath("/admin/denuncias");
  return { error: null };
}
'''

FILES["app/comunidad/page.tsx"] = r'''import Link from "next/link";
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
    const { data } = await supabase.from("profiles").select("full_name, region, role").eq("id", user.id).single();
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
      <AppNavbar user={user ? { email: user.email!, fullName: profile?.full_name, region: profile?.region, role: profile?.role } : null} />
      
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

# Actualizar PostCard para mostrar etiqueta de Observación o Denuncia
FILES["components/PostCard.tsx"] = r'''import Link from "next/link";
import { User, ShieldAlert, Camera, Leaf } from "lucide-react";

export type PostWithAuthor = {
  id: string;
  title: string;
  content: string;
  created_at: string;
  is_anonymous: boolean;
  is_report: boolean;
  type: string;
  status: string;
  author_id: string;
  attachment_url?: string | null;
  profiles: { full_name: string | null } | null;
};

export function PostCard({ post, currentUser }: { post: PostWithAuthor; currentUser: { id: string; role?: string } | null }) {
  const isRealAuthor = currentUser?.id === post.author_id;
  const isAdmin = currentUser?.role === 'admin';
  const showAuthor = !post.is_anonymous || isRealAuthor || isAdmin;
  
  const authorName = showAuthor ? (post.profiles?.full_name || "Monitor Comunitario") : "Denuncia Anónima";
  const isRemoved = post.status === 'removed';

  if (isRemoved && !isAdmin && !isRealAuthor) return null;

  return (
    <div className={`bg-white rounded-2xl p-5 sm:p-6 border ${isRemoved ? 'border-red-200 bg-red-50/50' : 'border-mist-200 hover:border-paramo-400 hover:shadow-md'} transition group relative`}>
      
      <div className="absolute top-5 right-5 flex gap-2">
        {isRemoved && <span className="text-xs font-bold text-red-600 bg-red-100 px-2 py-1 rounded-full">RETIRADA</span>}
        
        {post.type === 'report' && <span title="Denuncia" className="text-amber-600 bg-amber-50 p-1.5 rounded-full"><ShieldAlert className="w-4 h-4" /></span>}
        {post.type === 'observation' && <span title="Observación de Campo" className="text-emerald-600 bg-emerald-50 p-1.5 rounded-full"><Camera className="w-4 h-4" /></span>}
      </div>

      <Link href={`/comunidad/${post.id}`} className="block pr-16">
        <h3 className={`text-lg sm:text-xl font-bold line-clamp-2 ${isRemoved ? 'text-mist-500 line-through' : 'text-paramo-900 group-hover:text-paramo-700'}`}>
          {post.title}
        </h3>
        <p className="mt-2 text-sm text-mist-600 line-clamp-3">{post.content}</p>
      </Link>

      <div className="mt-4 flex items-center gap-2 text-xs text-mist-500">
        <User className="w-3.5 h-3.5" />
        {showAuthor ? (
          <Link href={`/perfil/${post.author_id}`} className="font-medium text-paramo-800 hover:underline hover:text-paramo-600">
            {authorName}
          </Link>
        ) : (
          <span className="font-medium text-mist-500 italic">{authorName}</span>
        )}
        <span>•</span>
        <span>{new Date(post.created_at).toLocaleDateString('es-CO')}</span>
      </div>
    </div>
  );
}
'''

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory: os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    print(f"[OK] {path}")
