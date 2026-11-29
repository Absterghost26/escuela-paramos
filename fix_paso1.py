import os

# 1. Cambiar el nombre en todos los archivos
replacements = {
    "Escuela Popular": "Escuela de Monitoreo Comunitario",
    "Escuela Viva de Páramos": "Escuela de Monitoreo Comunitario",
    "Escuela Viva de Paramos": "Escuela de Monitoreo Comunitario",
    "Escuela Viva": "Escuela de Monitoreo Comunitario",
    "Escuela de Páramos": "Escuela de Monitoreo Comunitario",
    "Escuela de Paramos": "Escuela de Monitoreo Comunitario"
}
for root, dirs, files in os.walk("."):
    if any(ignored in root for ignored in ["node_modules", ".next", ".git", "supabase"]): continue
    for file in files:
        if file.endswith((".tsx", ".ts")):
            path = os.path.join(root, file)
            with open(path, "r", encoding="utf-8") as f: content = f.read()
            orig = content
            for old, new in replacements.items(): content = content.replace(old, new)
            if content != orig:
                with open(path, "w", encoding="utf-8") as f: f.write(content)

FILES = {}

# 2. Actualizar Formulario de Denuncia
FILES["components/ReportForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { createReport, type ActionState } from "@/app/comunidad/actions";
import { Loader2, AlertCircle, Upload, ShieldCheck, UserCircle } from "lucide-react";
import Link from "next/link";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-red-600 hover:bg-red-700 text-white font-bold rounded-xl transition disabled:opacity-50 mt-4">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Publicar Denuncia"}
    </button>
  );
}

export function ReportForm({ phone }: { phone: string }) {
  const [state, formAction] = useFormState(createReport, { error: null });
  const lastFour = phone ? phone.slice(-4) : "No registrado";

  return (
    <form action={formAction} className="space-y-5">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}

      <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl space-y-3 text-sm text-amber-900">
        <p className="font-semibold">Aviso Legal</p>
        <p className="text-xs">Si se verifica que esta información es falsa o atenta contra la comunidad, se tomarán acciones legales y el perfil será bloqueado permanentemente.</p>
        <label className="flex items-start gap-2 cursor-pointer">
          <input type="checkbox" name="accept_warning" required className="mt-0.5 w-4 h-4 text-amber-600 rounded" />
          <span className="text-xs font-medium">Acepto los términos y asumo la responsabilidad de esta denuncia.</span>
        </label>
      </div>

      <div className="flex items-center gap-2 p-3 bg-mist-50 rounded-xl border border-mist-200">
        <input type="checkbox" id="is_anonymous" name="is_anonymous" className="w-4 h-4 text-paramo-600 rounded" />
        <label htmlFor="is_anonymous" className="text-sm font-medium cursor-pointer">Publicar como Anónimo (tu nombre no será público).</label>
      </div>

      <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-xl flex items-start gap-3">
        <ShieldCheck className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
        <div>
          <p className="text-sm font-bold text-emerald-900">Teléfono de verificación</p>
          <p className="text-xs text-emerald-700 mt-1">
            Tu denuncia quedará registrada con el celular terminado en <strong>****{lastFour}</strong>. 
            Si necesitas cambiarlo, puedes hacerlo en <Link href="/perfil" className="underline font-semibold">tu perfil</Link>.
          </p>
        </div>
      </div>

      <div>
        <label className="block text-sm font-semibold mb-1">Adjuntar evidencia (Foto/Video/PDF)</label>
        <label className="flex items-center justify-center gap-2 px-4 py-6 bg-mist-50 border-2 border-dashed border-mist-300 rounded-xl cursor-pointer hover:border-red-400 transition">
          <Upload className="w-5 h-5 text-mist-400" />
          <span className="text-sm text-mist-600">Subir archivo</span>
          <input type="file" name="attachment" accept="image/*,video/*,.pdf" className="hidden" />
        </label>
      </div>

      <input name="title" required placeholder="Titulo de la denuncia" className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-red-500 focus:outline-none" />
      <textarea name="content" required rows={5} placeholder="Describe detalladamente los hechos, ubicación y personas involucradas..." className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-red-500 focus:outline-none resize-none" />
      
      <SubmitBtn />
    </form>
  );
}
'''

# 3. Actualizar la página de denunciar para pasar el teléfono
FILES["app/comunidad/denunciar/page.tsx"] = r'''import { redirect } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { ReportForm } from "@/components/ReportForm";
import { ArrowLeft, ShieldAlert } from "lucide-react";

export default async function DenunciarPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login?redirectTo=/comunidad/denunciar");

  const { data: profile } = await supabase.from("profiles").select("full_name, region, phone, role").eq("id", user.id).single();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region, role: profile?.role, avatarUrl: profile?.avatar_url }} />
      <main className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link href="/comunidad?tab=denuncias" className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6 transition">
          <ArrowLeft className="w-4 h-4" /> Volver a Comunidad
        </Link>
        <div className="bg-white rounded-2xl border-2 border-red-100 shadow-sm p-6 sm:p-8">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center">
              <ShieldAlert className="w-6 h-6 text-red-600" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-paramo-900">Canal de Denuncias</h1>
              <p className="text-sm text-mist-600">Esta información será revisada por moderadores.</p>
            </div>
          </div>
          <ReportForm phone={profile?.phone || ""} />
        </div>
      </main>
    </div>
  );
}
'''

# 4. Actualizar Actions para que la denuncia tome el teléfono del perfil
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
  const acceptWarning = formData.get("accept_warning") === "on";

  if (!acceptWarning) return { error: "Debes aceptar el aviso legal." };

  // Obtener el telefono desde el perfil
  const { data: profile } = await supabase.from("profiles").select("phone").eq("id", user.id).single();
  if (!profile?.phone) return { error: "Debes registrar un número de celular en tu perfil antes de hacer una denuncia." };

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
    const { error: phoneErr } = await supabase.from("post_reports").insert({ post_id: post.id, contact_phone: profile.phone });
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

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory: os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    print(f"[OK] {path}")
