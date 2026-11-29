"use server";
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
