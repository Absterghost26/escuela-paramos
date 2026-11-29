import os

FILES = {}

# 1. Actualizar Server Actions para incluir updatePost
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
  const { data: post, error } = await supabase.from("posts").insert({ author_id: user.id, title, content, type: 'post' }).select("id").single();
  if (error) return { error: error.message };
  revalidatePath("/comunidad");
  redirect(`/comunidad/${post.id}`);
}

export async function updatePost(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  
  const id = String(formData.get("id"));
  const title = String(formData.get("title"));
  const content = String(formData.get("content"));

  const { error } = await supabase.from("posts").update({ title, content }).eq("id", id).eq("author_id", user.id);
  if (error) return { error: error.message };
  
  revalidatePath("/comunidad");
  revalidatePath(`/comunidad/${id}`);
  redirect(`/comunidad/${id}`);
}

export async function createReport(_prev: ActionState, formData: FormData): Promise<ActionState> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  const title = String(formData.get("title"));
  const content = String(formData.get("content"));
  const isAnonymous = formData.get("is_anonymous") === "on";
  const acceptWarning = formData.get("accept_warning") === "on";
  if (!acceptWarning) return { error: "Debes aceptar el aviso legal." };
  const { data: profile } = await supabase.from("profiles").select("phone").eq("id", user.id).single();
  if (!profile?.phone) return { error: "Debes registrar un celular en tu perfil antes de denunciar." };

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
  
  const { data: post, error } = await supabase.from("posts").insert({ author_id: user.id, title, content, type: 'report', is_report: true, is_anonymous: isAnonymous, attachment_url: attachmentUrl }).select("id").single();
  if (error) return { error: error.message };
  if (post) {
    await supabase.from("post_reports").insert({ post_id: post.id, contact_phone: profile.phone });
    await supabase.from("admin_notifications").insert({ post_id: post.id });
  }
  revalidatePath("/comunidad");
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
  if (profile?.role !== 'admin' && user.id !== (await supabase.from("posts").select("author_id").eq("id", postId).single()).data?.author_id) return { error: "No autorizado" };

  await supabase.from("posts").update({ status: 'removed' }).eq("id", postId);
  revalidatePath("/comunidad");
  return { error: null };
}
'''

# 2. Página de editar post
FILES["app/comunidad/[id]/edit/page.tsx"] = r'''import { notFound, redirect } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { EditPostForm } from "@/components/EditPostForm";
import { ArrowLeft } from "lucide-react";

export default async function EditPostPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: post } = await supabase.from("posts").select("*").eq("id", params.id).single();
  if (!post || post.author_id !== user.id) notFound();

  const { data: profile } = await supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region, role: profile?.role, avatarUrl: profile?.avatar_url }} />
      <main className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link href={`/comunidad/${post.id}`} className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6">
          <ArrowLeft className="w-4 h-4" /> Volver a la publicación
        </Link>
        <div className="bg-white rounded-2xl p-6 sm:p-8 border border-mist-200 shadow-sm">
          <h1 className="text-2xl font-bold text-paramo-900 mb-6">Editar publicación</h1>
          <EditPostForm post={post} />
        </div>
      </main>
    </div>
  );
}
'''

FILES["components/EditPostForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { updatePost, type ActionState } from "@/app/comunidad/actions";
import { Loader2, AlertCircle } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl transition disabled:opacity-50">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Guardar cambios"}
    </button>
  );
}

export function EditPostForm({ post }: { post: any }) {
  const [state, formAction] = useFormState(updatePost, { error: null });
  return (
    <form action={formAction} className="space-y-4">
      <input type="hidden" name="id" value={post.id} />
      {state?.error && <div className="p-3 bg-red-50 text-red-700 text-sm rounded-xl">{state.error}</div>}
      <input name="title" defaultValue={post.title} required className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500" />
      <textarea name="content" defaultValue={post.content} required rows={6} className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 resize-none" />
      <SubmitBtn />
    </form>
  );
}
'''

# 3. Actualizar Mi Perfil (con AvatarUpload y Estadísticas)
FILES["app/perfil/page.tsx"] = r'''import { redirect } from "next/navigation";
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
'''

# 4. Actualizar Perfil Público (con FollowButton)
FILES["app/perfil/[id]/page.tsx"] = r'''import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { FollowButton } from "@/components/FollowButton";
import { MapPin, BookOpen, MessageSquare, ShieldCheck, Users } from "lucide-react";

export default async function PublicProfilePage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();

  const { data: profile } = await supabase.from("profiles").select("*").eq("id", params.id).single();
  if (!profile) notFound();

  let myProfile = null;
  let isFollowing = false;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single();
    myProfile = data;
    const { data: follow } = await supabase.from("follows").select("*").eq("follower_id", user.id).eq("following_id", params.id).maybeSingle();
    isFollowing = !!follow;
  }

  const isMe = user?.id === params.id;
  const isAdmin = myProfile?.role === 'admin';

  let postsQuery = supabase.from("posts").select("*, profiles(full_name)").eq("author_id", params.id).order("created_at", { ascending: false });
  if (!isMe && !isAdmin) postsQuery = postsQuery.eq("is_anonymous", false).eq("status", "active");

  const [{ data: posts }, { data: progress }, { data: followers }] = await Promise.all([
    postsQuery,
    supabase.from("lesson_progress").select("id").eq("user_id", params.id),
    supabase.from("follows").select("follower_id").eq("following_id", params.id),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={user ? { email: user.email!, fullName: myProfile?.full_name, region: myProfile?.region, role: myProfile?.role, avatarUrl: myProfile?.avatar_url } : null} />
      
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="bg-white rounded-3xl p-6 sm:p-8 border border-mist-200 shadow-sm mb-8 relative overflow-hidden">
          <div className="absolute top-0 left-0 right-0 h-32 bg-gradient-to-r from-paramo-600 to-paramo-800" />
          
          <div className="relative mt-12 sm:mt-8 flex flex-col sm:flex-row sm:items-end gap-5">
            <div className="w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-paramo-100 border-4 border-white shadow-lg flex items-center justify-center overflow-hidden text-4xl sm:text-5xl font-bold text-paramo-700">
              {profile.avatar_url ? (
                <img src={profile.avatar_url} alt="Avatar" className="w-full h-full object-cover" />
              ) : (
                profile.full_name?.[0]?.toUpperCase()
              )}
            </div>
            <div className="pb-2 flex-1">
              <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900 flex items-center gap-2">
                {profile.full_name || "Monitor"}
                {profile.role === 'admin' && <span className="text-xs font-semibold bg-paramo-100 text-paramo-700 px-2 py-1 rounded-full flex items-center gap-1"><ShieldCheck className="w-3.5 h-3.5" /> Admin</span>}
              </h1>
              <div className="flex flex-wrap items-center gap-3 text-sm text-mist-600 mt-1">
                <span className="flex items-center gap-1"><MapPin className="w-4 h-4" /> {profile.region || "Sin región"}</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><BookOpen className="w-4 h-4" /> {progress?.length || 0} lecciones</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><Users className="w-4 h-4" /> {followers?.length || 0} seguidores</span>
              </div>
            </div>
            {!isMe && user && (
              <div className="pb-2">
                <FollowButton targetId={params.id} initialFollowing={isFollowing} currentUserId={user.id} />
              </div>
            )}
          </div>
        </div>

        <div>
          <h2 className="text-lg font-bold text-paramo-900 mb-4 flex items-center gap-2"><MessageSquare className="w-5 h-5 text-paramo-600" /> Publicaciones</h2>
          <div className="space-y-4">
            {(!posts || posts.length === 0) ? (
              <div className="bg-white rounded-2xl p-8 border border-dashed border-mist-300 text-center">
                <p className="text-mist-500">Este usuario aún no tiene publicaciones visibles.</p>
              </div>
            ) : (
              (posts as PostWithAuthor[]).map((post) => (
                <PostCard key={post.id} post={post} currentUser={user ? { id: user.id, role: myProfile?.role, avatarUrl: myProfile?.avatar_url } : null} />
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
    if directory: os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    print(f"[OK] {path}")
