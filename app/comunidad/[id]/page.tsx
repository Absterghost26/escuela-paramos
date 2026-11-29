import { notFound } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, MessageSquare, User, LogIn } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { CommentForm } from "@/components/CommentForm";

export default async function PostDetailPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();

  let profile = null;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single();
    profile = data;
  }

  const [{ data: post }, { data: comments }] = await Promise.all([
    supabase.from("posts").select("*, profiles(full_name)").eq("id", params.id).single(),
    supabase.from("comments").select("*, profiles(full_name)").eq("post_id", params.id).order("created_at", { ascending: true }),
  ]);

  if (!post) notFound();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar 
        user={user ? { 
          email: user.email!, 
          fullName: profile?.full_name, 
          region: profile?.region, 
          role: profile?.role, 
          avatarUrl: profile?.avatar_url 
        } : null} 
      />
      
      <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link href="/comunidad" className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6">
          <ArrowLeft className="w-4 h-4" /> Volver a comunidad
        </Link>

        <article className="bg-white rounded-2xl p-6 sm:p-8 border border-mist-200 shadow-sm">
          <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900">{post.title}</h1>
          <div className="mt-3 flex items-center gap-2 text-xs text-mist-500 pb-6 border-b border-mist-100">
            <User className="w-3.5 h-3.5" />
            <span className="font-medium text-paramo-800">{(post.profiles as any)?.full_name || "Monitor"}</span>
            <span>•</span>
            <span>{new Date(post.created_at).toLocaleString('es-CO')}</span>
          </div>
          <div className="mt-6 text-mist-700 leading-relaxed whitespace-pre-line">{post.content}</div>
        </article>

        <div className="mt-8">
          <h2 className="text-lg font-bold text-paramo-900 mb-4 flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-paramo-600" /> Respuestas ({(comments || []).length})
          </h2>
          
          <div className="space-y-4">
            {(comments || []).map(comment => (
              <div key={comment.id} className="bg-white rounded-xl p-4 border border-mist-200">
                <div className="flex items-center gap-2 text-xs text-mist-500 mb-2">
                  <User className="w-3 h-3" />
                  <span className="font-medium text-paramo-800">{(comment.profiles as any)?.full_name || "Monitor"}</span>
                  <span>•</span>
                  <span>{new Date(comment.created_at).toLocaleString('es-CO')}</span>
                </div>
                <p className="text-sm text-mist-700 whitespace-pre-line">{comment.content}</p>
              </div>
            ))}
          </div>

          <div className="mt-4 bg-white rounded-xl p-4 border border-mist-200">
            {user ? (
              <CommentForm postId={post.id} />
            ) : (
              <div className="text-center py-4">
                <p className="text-sm text-mist-600 mb-3">Inicia sesión para responder a esta publicación.</p>
                <Link href="/login" className="inline-flex items-center gap-2 px-5 py-2 bg-paramo-700 text-white rounded-lg font-semibold hover:bg-paramo-800 transition">
                  <LogIn className="w-4 h-4" /> Iniciar Sesión
                </Link>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
