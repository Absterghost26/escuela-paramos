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
  
  const { data, error } = await supabase.from("posts").insert({ author_id: user.id, title, content }).select("id").single();
  if (error) return { error: error.message };
  
  revalidatePath("/comunidad");
  redirect(`/comunidad/${data.id}`);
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
