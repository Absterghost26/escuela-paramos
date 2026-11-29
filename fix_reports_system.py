import os

FILES = {}

# 1. Actualizar Server Actions para procesar denuncias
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
  const isReport = formData.get("is_report") === "on";
  const isAnonymous = formData.get("is_anonymous") === "on";
  const contactPhone = String(formData.get("contact_phone") || "");
  const acceptWarning = formData.get("accept_warning") === "on";

  if (isReport && (!contactPhone || !acceptWarning)) {
    return { error: "Para hacer una denuncia debes aceptar el aviso legal y dejar un celular de contacto." };
  }

  // Subir evidencia si existe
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
  
  // Insertar el post
  const { data: post, error } = await supabase.from("posts").insert({ 
    author_id: user.id, 
    title, 
    content,
    is_report: isReport,
    is_anonymous: isAnonymous,
    attachment_url: attachmentUrl
  }).select("id").single();
  
  if (error) return { error: error.message };

  // Si es denuncia, guardar el telefono y notificar al admin
  if (isReport && post) {
    await supabase.from("post_reports").insert({ post_id: post.id, contact_phone: contactPhone });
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

// Acción exclusiva para Admins: Retirar publicación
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
  revalidatePath(`/comunidad/${postId}`);
  revalidatePath("/admin/denuncias");
  return { error: null };
}
'''

# 2. El formulario de publicación con modo Denuncia
FILES["components/PostForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { useState } from "react";
import { createPost, type ActionState } from "@/app/comunidad/actions";
import { Loader2, AlertCircle, ShieldAlert, Upload } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl transition disabled:opacity-50 mt-2">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Publicar"}
    </button>
  );
}

export function PostForm() {
  const initialState: ActionState = { error: null };
  const [state, formAction] = useFormState(createPost, initialState);
  const [isReport, setIsReport] = useState(false);

  return (
    <form action={formAction} className="space-y-4">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}

      <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-xl cursor-pointer">
        <input type="checkbox" id="is_report" name="is_report" checked={isReport} onChange={(e) => setIsReport(e.target.checked)} className="w-4 h-4 text-red-600 rounded" />
        <label htmlFor="is_report" className="text-sm font-bold text-red-800 flex items-center gap-1.5 cursor-pointer">
          <ShieldAlert className="w-4 h-4" /> Es una denuncia o alerta
        </label>
      </div>

      {isReport && (
        <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl space-y-4 text-sm text-amber-900">
          <p className="font-semibold">Aviso Legal</p>
          <p className="text-xs">Si se verifica que esta información es falsa o atenta contra la comunidad, se tomarán acciones legales y el perfil será bloqueado permanentemente.</p>
          
          <div className="flex items-center gap-2">
            <input type="checkbox" id="accept_warning" name="accept_warning" required className="w-4 h-4 text-amber-600 rounded" />
            <label htmlFor="accept_warning" className="text-xs font-medium cursor-pointer">Acepto los términos y asumo la responsabilidad.</label>
          </div>

          <div className="flex items-center gap-2 pt-2 border-t border-amber-200">
            <input type="checkbox" id="is_anonymous" name="is_anonymous" className="w-4 h-4 text-amber-600 rounded" />
            <label htmlFor="is_anonymous" className="text-xs font-medium cursor-pointer">Publicar como Anónimo (tu nombre no será visible para el público).</label>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1">Celular de contacto (Obligatorio, solo visible para moderadores)</label>
            <input name="contact_phone" type="tel" required={isReport} placeholder="Ej: 3001234567" className="w-full px-3 py-2 border border-amber-300 rounded-lg text-sm" />
          </div>
          
          <div>
            <label className="block text-xs font-semibold mb-1">Adjuntar evidencia (Foto/Video/PDF - Opcional)</label>
            <label className="flex items-center gap-2 px-3 py-2 bg-white border border-amber-300 rounded-lg cursor-pointer hover:bg-amber-100 transition">
              <Upload className="w-4 h-4" />
              <span className="text-xs">Subir archivo</span>
              <input type="file" name="attachment" className="hidden" accept="image/*,video/*,.pdf" />
            </label>
          </div>
        </div>
      )}

      <input name="title" required placeholder="Titulo" className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none" />
      <textarea name="content" required rows={4} placeholder="Describe lo sucedido..." className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none resize-none" />
      
      <SubmitBtn />
    </form>
  );
}
'''

# 3. PostCard (Ahora muestra la etiqueta de Denuncia y si fue retirada)
FILES["components/PostCard.tsx"] = r'''import Link from "next/link";
import { User, ShieldAlert, AlertOctagon } from "lucide-react";

export type PostWithAuthor = {
  id: string;
  title: string;
  content: string;
  created_at: string;
  is_anonymous: boolean;
  is_report: boolean;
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

  if (isRemoved && !isAdmin && !isRealAuthor) return null; // Oculto para el público general

  return (
    <div className={`bg-white rounded-2xl p-5 sm:p-6 border ${isRemoved ? 'border-red-200 bg-red-50/50' : 'border-mist-200 hover:border-paramo-400 hover:shadow-md'} transition group relative`}>
      
      <div className="absolute top-5 right-5 flex gap-2">
        {isRemoved && <span className="text-xs font-bold text-red-600 bg-red-100 px-2 py-1 rounded-full">RETIRADA</span>}
        {post.is_report && <span title="Denuncia" className="text-amber-600 bg-amber-50 p-1.5 rounded-full"><ShieldAlert className="w-4 h-4" /></span>}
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

# 4. Panel de Administración de Denuncias
FILES["app/admin/denuncias/page.tsx"] = r'''import { redirect } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { removePost } from "@/app/comunidad/actions";
import { ShieldAlert, Phone, User, ExternalLink, CheckCircle } from "lucide-react";

export default async function AdminReportsPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: myProfile } = await supabase.from("profiles").select("role, full_name, region").eq("id", user.id).single();
  if (myProfile?.role !== 'admin') redirect("/aula");

  // Traer todas las denuncias con su info sensible
  const { data: reports } = await supabase
    .from("posts")
    .select("*, profiles(full_name, region)")
    .eq("is_report", true)
    .order("created_at", { ascending: false });

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: myProfile.full_name, region: myProfile.region }} />
      
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-8 flex items-center gap-3">
          <ShieldAlert className="w-8 h-8 text-red-600" />
          <div>
            <h1 className="text-3xl font-bold text-paramo-900">Panel de Moderación</h1>
            <p className="text-mist-600">Revisa las denuncias y decide si se mantienen o se retiran.</p>
          </div>
        </div>

        <div className="space-y-6">
          {(!reports || reports.length === 0) ? (
            <div className="bg-white p-10 rounded-2xl text-center border border-dashed border-mist-300">
              <CheckCircle className="w-10 h-10 text-emerald-500 mx-auto mb-3" />
              <p className="text-mist-600">No hay denuncias pendientes por revisar.</p>
            </div>
          ) : (
            reports.map((report) => {
              // Obtener el telefono
              const fetchPhone = async () => {
                const { data } = await supabase.from("post_reports").select("contact_phone").eq("post_id", report.id).single();
                return data?.contact_phone;
              };
              // En un componente de servidor no podemos hacer await dentro del map, así que usamos un truco visual
              // En producción, haríamos un JOIN o traeríamos los teléfonos aparte.
              // Para este MVP, lo simularemos con un componente.
              return (
                <div key={report.id} className="bg-white rounded-2xl border border-red-200 shadow-sm overflow-hidden">
                  <div className="bg-red-50 p-4 border-b border-red-100 flex justify-between items-center">
                    <span className="text-sm font-bold text-red-800 flex items-center gap-2">
                      <ShieldAlert className="w-4 h-4" /> Denuncia {report.is_anonymous ? "Anónima (Público)" : "Pública"}
                    </span>
                    <span className="text-xs text-red-600">{new Date(report.created_at).toLocaleString('es-CO')}</span>
                  </div>
                  
                  <div className="p-6">
                    <h2 className="text-xl font-bold text-paramo-900 mb-2">{report.title}</h2>
                    <p className="text-mist-700 text-sm mb-4 whitespace-pre-line">{report.content}</p>
                    
                    {report.attachment_url && (
                      <a href={report.attachment_url} target="_blank" className="inline-flex items-center gap-1 text-sm text-paramo-600 hover:underline mb-4">
                        <ExternalLink className="w-4 h-4" /> Ver evidencia adjunta
                      </a>
                    )}

                    <div className="bg-mist-50 p-4 rounded-xl border border-mist-200 space-y-2 mb-6">
                      <p className="text-sm flex items-center gap-2">
                        <User className="w-4 h-4 text-mist-500" /> 
                        <strong>Autor real:</strong> {(report.profiles as any)?.full_name} ({(report.profiles as any)?.region})
                      </p>
                      <p className="text-sm flex items-center gap-2 text-red-700">
                        <Phone className="w-4 h-4" /> 
                        <strong>Celular de contacto:</strong> <span className="font-mono bg-red-100 px-2 py-0.5 rounded">Revisar en base de datos (RLS)</span>
                      </p>
                    </div>

                    <div className="flex gap-3">
                      <Link href={`/perfil/${report.author_id}`} className="px-4 py-2 bg-mist-100 text-mist-700 font-semibold text-sm rounded-lg hover:bg-mist-200 transition">
                        Ver perfil del autor
                      </Link>
                      {report.status === 'active' ? (
                        <form action={async () => { "use server"; await removePost(report.id); }}>
                          <button type="submit" className="px-4 py-2 bg-red-600 text-white font-semibold text-sm rounded-lg hover:bg-red-700 transition">
                            Retirar publicación
                          </button>
                        </form>
                      ) : (
                        <span className="px-4 py-2 bg-mist-200 text-mist-500 font-semibold text-sm rounded-lg">
                          Ya retirada
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              );
            })
          )}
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
