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
'''

FILES["components/PostForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { createPost, type ActionState } from "@/app/comunidad/actions";
import { Loader2, AlertCircle } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl transition disabled:opacity-50">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Publicar en la comunidad"}
    </button>
  );
}

export function PostForm() {
  const initialState: ActionState = { error: null };
  const [state, formAction] = useFormState(createPost, initialState);
  return (
    <form action={formAction} className="space-y-4">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}
      <input name="title" required placeholder="Titulo de tu publicacion" className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none" />
      <textarea name="content" required rows={4} placeholder="Comparte un saber, una pregunta o coordina una actividad..." className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none resize-none" />
      <SubmitBtn />
    </form>
  );
}
'''

FILES["components/CommentForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { createComment, type ActionState } from "@/app/comunidad/actions";
import { Loader2 } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="px-5 py-2 bg-paramo-100 text-paramo-800 font-semibold rounded-lg hover:bg-paramo-200 transition disabled:opacity-50">
      {pending ? <Loader2 className="w-4 h-4 animate-spin" /> : "Responder"}
    </button>
  );
}

export function CommentForm({ postId }: { postId: string }) {
  const initialState: ActionState = { error: null };
  const [state, formAction] = useFormState(createComment, initialState);
  return (
    <form action={formAction} className="mt-6 flex gap-3 items-start">
      <input type="hidden" name="postId" value={postId} />
      <textarea name="content" required rows={2} placeholder="Escribe una respuesta..." className="flex-1 px-4 py-3 bg-white border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none resize-none" />
      <SubmitBtn />
    </form>
  );
}
'''

for path, content in FILES.items():
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")
