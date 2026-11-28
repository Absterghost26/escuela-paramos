"use client";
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
