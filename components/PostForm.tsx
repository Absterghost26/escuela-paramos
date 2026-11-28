"use client";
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
