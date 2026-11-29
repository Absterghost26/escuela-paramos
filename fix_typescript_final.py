import os

FILES = {}

# 1. Reescribir las actions con la firma correcta (Promise<void>)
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
  
  const { data: post, error } = await supabase.from("posts").insert({ 
    author_id: user.id, title, content, is_report: isReport, is_anonymous: isAnonymous, attachment_url: attachmentUrl
  }).select("id").single();
  
  if (error) return { error: error.message };

  if (isReport && post) {
    const { error: phoneErr } = await supabase.from("post_reports").insert({ post_id: post.id, contact_phone: contactPhone });
    if (phoneErr) {
      await supabase.from("posts").delete().eq("id", post.id);
      return { error: "Hubo un error de seguridad al guardar el celular." };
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

// Función corregida: Ahora devuelve Promise<void> en lugar de un objeto
export async function removePost(postId: string): Promise<void> {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return;

  const { data: profile } = await supabase.from("profiles").select("role").eq("id", user.id).single();
  if (profile?.role !== 'admin') return;

  const { error } = await supabase.from("posts").update({ status: 'removed' }).eq("id", postId);
  if (error) {
    console.error("Error al retirar:", error.message);
    return;
  }

  await supabase.from("admin_notifications").update({ is_read: true }).eq("post_id", postId);
  
  revalidatePath("/comunidad");
  revalidatePath(`/comunidad/${postId}`);
  revalidatePath("/admin/denuncias");
}
'''

for path, content in FILES.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path} reescrito.")

print("\nListo. Error de TypeScript corregido.")
