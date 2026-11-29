import os

FILES = {}

# 1. Actualizar el Action para evitar denuncias sin teléfono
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
  
  // Insertar el post principal
  const { data: post, error } = await supabase.from("posts").insert({ 
    author_id: user.id, 
    title, 
    content,
    is_report: isReport,
    is_anonymous: isAnonymous,
    attachment_url: attachmentUrl
  }).select("id").single();
  
  if (error) return { error: error.message };

  // Si es denuncia, guardar el telefono. Si falla, borramos el post para no dejar datos incompletos.
  if (isReport && post) {
    const { error: phoneErr } = await supabase.from("post_reports").insert({ post_id: post.id, contact_phone: contactPhone });
    
    if (phoneErr) {
      console.error("Error guardando telefono:", phoneErr);
      await supabase.from("posts").delete().eq("id", post.id);
      return { error: "Hubo un error de seguridad al guardar el celular. Intenta de nuevo." };
    }
    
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

# 2. Actualizar Panel de Admin para hacer 2 consultas y emparejar los telefonos manualmente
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

  // 1. Traer las denuncias con el perfil del autor
  const { data: reports } = await supabase
    .from("posts")
    .select("*, profiles(full_name, region)")
    .eq("is_report", true)
    .order("created_at", { ascending: false });

  // 2. Traer los telefonos de esas denuncias
  const reportIds = (reports || []).map(r => r.id);
  const { data: phones } = await supabase
    .from("post_reports")
    .select("post_id, contact_phone")
    .in("post_id", reportIds);

  // 3. Crear un "diccionario" para buscar el telefono rapidamente
  const phoneMap = new Map((phones || []).map(p => [p.post_id, p.contact_phone]));

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: myProfile.full_name, region: myProfile.region, role: myProfile.role }} />
      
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
              const contactPhone = phoneMap.get(report.id);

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
                        <strong>Celular de contacto:</strong> 
                        <span className="font-mono bg-red-100 px-2 py-0.5 rounded">
                          {contactPhone || "No registrado"}
                        </span>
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

print("\nListo. Permisos de base de datos corregidos y panel de admin actualizado.")
