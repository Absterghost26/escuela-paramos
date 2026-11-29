"use client";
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
