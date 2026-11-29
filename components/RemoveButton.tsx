"use client";
import { useState } from "react";
import { removePost } from "@/app/comunidad/actions";
import { Loader2 } from "lucide-react";

export function RemoveButton({ postId }: { postId: string }) {
  const [loading, setLoading] = useState(false);

  async function handleClick() {
    if (!confirm("¿Estás seguro de retirar esta publicación?")) return;
    setLoading(true);
    const res = await removePost(postId);
    setLoading(false);
    if (res?.error) alert(res.error);
  }

  return (
    <button 
      onClick={handleClick} 
      disabled={loading}
      className="px-4 py-2 bg-red-600 text-white font-semibold text-sm rounded-lg hover:bg-red-700 transition disabled:opacity-50 flex items-center gap-2"
    >
      {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
      {loading ? "Retirando..." : "Retirar publicación"}
    </button>
  );
}
