import Link from "next/link";
import { User, ShieldAlert, Camera, Leaf } from "lucide-react";

export type PostWithAuthor = {
  id: string;
  title: string;
  content: string;
  created_at: string;
  is_anonymous: boolean;
  is_report: boolean;
  type: string;
  status: string;
  author_id: string;
  attachment_url?: string | null;
  profiles: { full_name: string | null } | null;
};

export function PostCard({ post, currentUser }: { post: PostWithAuthor; currentUser: { id: string; role?: string } | null }) {
  const isRealAuthor = currentUser?.id === post.author_id;
  const isAdmin = currentUser?.role === 'admin';
  const showAuthor = !post.is_anonymous || isRealAuthor || isAdmin;
  
  const authorName = showAuthor ? (post.profiles?.full_name || "Monitor Comunitario") : "Denuncia Anónima";
  const isRemoved = post.status === 'removed';

  if (isRemoved && !isAdmin && !isRealAuthor) return null;

  return (
    <div className={`bg-white rounded-2xl p-5 sm:p-6 border ${isRemoved ? 'border-red-200 bg-red-50/50' : 'border-mist-200 hover:border-paramo-400 hover:shadow-md'} transition group relative`}>
      
      <div className="absolute top-5 right-5 flex gap-2">
        {isRemoved && <span className="text-xs font-bold text-red-600 bg-red-100 px-2 py-1 rounded-full">RETIRADA</span>}
        
        {post.type === 'report' && <span title="Denuncia" className="text-amber-600 bg-amber-50 p-1.5 rounded-full"><ShieldAlert className="w-4 h-4" /></span>}
        {post.type === 'observation' && <span title="Observación de Campo" className="text-emerald-600 bg-emerald-50 p-1.5 rounded-full"><Camera className="w-4 h-4" /></span>}
      </div>

      <Link href={`/comunidad/${post.id}`} className="block pr-16">
        <h3 className={`text-lg sm:text-xl font-bold line-clamp-2 ${isRemoved ? 'text-mist-500 line-through' : 'text-paramo-900 group-hover:text-paramo-700'}`}>
          {post.title}
        </h3>
        <p className="mt-2 text-sm text-mist-600 line-clamp-3">{post.content}</p>
      </Link>

      <div className="mt-4 flex items-center gap-2 text-xs text-mist-500">
        <User className="w-3.5 h-3.5" />
        {showAuthor ? (
          <Link href={`/perfil/${post.author_id}`} className="font-medium text-paramo-800 hover:underline hover:text-paramo-600">
            {authorName}
          </Link>
        ) : (
          <span className="font-medium text-mist-500 italic">{authorName}</span>
        )}
        <span>•</span>
        <span>{new Date(post.created_at).toLocaleDateString('es-CO')}</span>
      </div>
    </div>
  );
}
