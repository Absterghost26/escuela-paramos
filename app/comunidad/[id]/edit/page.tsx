import { notFound, redirect } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { EditPostForm } from "@/components/EditPostForm";
import { ArrowLeft } from "lucide-react";

export default async function EditPostPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: post } = await supabase.from("posts").select("*").eq("id", params.id).single();
  if (!post || post.author_id !== user.id) notFound();

  const { data: profile } = await supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region, role: profile?.role, avatarUrl: profile?.avatar_url }} />
      <main className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link href={`/comunidad/${post.id}`} className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6">
          <ArrowLeft className="w-4 h-4" /> Volver a la publicación
        </Link>
        <div className="bg-white rounded-2xl p-6 sm:p-8 border border-mist-200 shadow-sm">
          <h1 className="text-2xl font-bold text-paramo-900 mb-6">Editar publicación</h1>
          <EditPostForm post={post} />
        </div>
      </main>
    </div>
  );
}
