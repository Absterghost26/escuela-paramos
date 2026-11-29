"use client";
import Link from "next/link";
import { User, ShieldAlert, Camera, MoreVertical, Trash2, Edit } from "lucide-react";
import { useState } from "react";
import { removePost } from "@/app/comunidad/actions";
import { useRouter } from "next/navigation";

export type PostWithAuthor = {
  id: string; title: string; content: string; created_at: string; is_anonymous: boolean; is_report: boolean; type: string; status: string; author_id: string; attachment_url?: string | null; profiles: { full_name: string | null; avatar_url?: string | null } | null;
};

export function PostCard({ post, currentUser }: { post: PostWithAuthor; currentUser: { id: string; role?: string; avatarUrl?: string | null } | null }) {
  const [menuOpen, setMenuOpen] = useState(false);
  const isRealAuthor = currentUser?.id === post.author_id;
  const isAdmin = currentUser?.role === 'admin';
  const showAuthor = !post.is_anonymous || isRealAuthor || isAdmin;
  const authorName = showAuthor ? (post.profiles?.full_name || "Monitor Comunitario") : "Denuncia Anónima";
  const isRemoved = post.status === 'removed';
  const router = useRouter();

  async function handleDelete() {
    if (!confirm("¿Ocultar esta publicación? (El admin conservará el registro)")) return;
    await removePost(post.id);
    router.refresh();
  }

  if (isRemoved && !isAdmin && !isRealAuthor) return null;

  return (
    <div className={`bg-white rounded-2xl p-5 sm:p-6 border ${isRemoved ? 'border-red-200 bg-red-50/50 opacity-70' : 'border-mist-200 hover:border-paramo-400 hover:shadow-md'} transition group relative`}>
      
      <div className="absolute top-5 right-5 flex gap-2">
        {isRemoved && <span className="text-xs font-bold text-red-600 bg-red-100 px-2 py-1 rounded-full">ELIMINADA</span>}
        {post.type === 'report' && <span title="Denuncia" className="text-amber-600 bg-amber-50 p-1.5 rounded-full"><ShieldAlert className="w-4 h-4" /></span>}
        {post.type === 'observation' && <span title="Observación de Campo" className="text-emerald-600 bg-emerald-50 p-1.5 rounded-full"><Camera className="w-4 h-4" /></span>}
        
        {(isRealAuthor || isAdmin) && !isRemoved && (
          <div className="relative">
            <button onClick={() => setMenuOpen(!menuOpen)} className="p-1.5 text-mist-400 hover:text-mist-700 rounded-full hover:bg-mist-100">
              <MoreVertical className="w-4 h-4" />
            </button>
            {menuOpen && (
              <>
                <div className="fixed inset-0 z-10" onClick={() => setMenuOpen(false)} />
                <div className="absolute right-0 top-8 w-40 bg-white shadow-lg rounded-xl border border-mist-200 py-1 z-20">
                  {isRealAuthor && (
                    <Link href={`/comunidad/${post.id}/edit`} className="flex items-center gap-2 px-3 py-2 text-sm text-mist-700 hover:bg-mist-50">
                      <Edit className="w-3.5 h-3.5" /> Editar
                    </Link>
                  )}
                  <button onClick={handleDelete} className="w-full flex items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-red-50 text-left">
                    <Trash2 className="w-3.5 h-3.5" /> Eliminar
                  </button>
                </div>
              </>
            )}
          </div>
        )}
      </div>

      <Link href={`/comunidad/${post.id}`} className="block pr-16">
        <h3 className={`text-lg sm:text-xl font-bold line-clamp-2 ${isRemoved ? 'text-mist-500 line-through' : 'text-paramo-900 group-hover:text-paramo-700'}`}>
          {post.title}
        </h3>
        <p className="mt-2 text-sm text-mist-600 line-clamp-3">{post.content}</p>
      </Link>

      <div className="mt-4 flex items-center gap-2 text-xs text-mist-500">
        <div className="w-5 h-5 rounded-full bg-paramo-100 flex items-center justify-center overflow-hidden">
          {post.profiles?.avatar_url && showAuthor ? (
            <img src={post.profiles.avatar_url} className="w-full h-full object-cover" />
          ) : (
            <User className="w-3 h-3" />
          )}
        </div>
        {showAuthor ? (
          <Link href={`/perfil/${post.author_id}`} className="font-medium text-paramo-800 hover:underline">{authorName}</Link>
        ) : (
          <span className="font-medium text-mist-500 italic">{authorName}</span>
        )}
        <span>•</span>
        <span>{new Date(post.created_at).toLocaleDateString('es-CO')}</span>
      </div>
    </div>
  );
}
