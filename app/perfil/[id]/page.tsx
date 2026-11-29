import { notFound } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostCard, type PostWithAuthor } from "@/components/PostCard";
import { FollowButton } from "@/components/FollowButton";
import { MapPin, BookOpen, MessageSquare, ShieldCheck, Users } from "lucide-react";

export default async function PublicProfilePage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();

  const { data: profile } = await supabase.from("profiles").select("*").eq("id", params.id).single();
  if (!profile) notFound();

  let myProfile = null;
  let isFollowing = false;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region, role, avatar_url").eq("id", user.id).single();
    myProfile = data;
    const { data: follow } = await supabase.from("follows").select("*").eq("follower_id", user.id).eq("following_id", params.id).maybeSingle();
    isFollowing = !!follow;
  }

  const isMe = user?.id === params.id;
  const isAdmin = myProfile?.role === 'admin';

  let postsQuery = supabase.from("posts").select("*, profiles(full_name)").eq("author_id", params.id).order("created_at", { ascending: false });
  if (!isMe && !isAdmin) postsQuery = postsQuery.eq("is_anonymous", false).eq("status", "active");

  const [{ data: posts }, { data: progress }, { data: followers }] = await Promise.all([
    postsQuery,
    supabase.from("lesson_progress").select("id").eq("user_id", params.id),
    supabase.from("follows").select("follower_id").eq("following_id", params.id),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={user ? { email: user.email!, fullName: myProfile?.full_name, region: myProfile?.region, role: myProfile?.role, avatarUrl: myProfile?.avatar_url } : null} />
      
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="bg-white rounded-3xl p-6 sm:p-8 border border-mist-200 shadow-sm mb-8 relative overflow-hidden">
          <div className="absolute top-0 left-0 right-0 h-32 bg-gradient-to-r from-paramo-600 to-paramo-800" />
          
          <div className="relative mt-12 sm:mt-8 flex flex-col sm:flex-row sm:items-end gap-5">
            <div className="w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-paramo-100 border-4 border-white shadow-lg flex items-center justify-center overflow-hidden text-4xl sm:text-5xl font-bold text-paramo-700">
              {profile.avatar_url ? (
                <img src={profile.avatar_url} alt="Avatar" className="w-full h-full object-cover" />
              ) : (
                profile.full_name?.[0]?.toUpperCase()
              )}
            </div>
            <div className="pb-2 flex-1">
              <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900 flex items-center gap-2">
                {profile.full_name || "Monitor"}
                {profile.role === 'admin' && <span className="text-xs font-semibold bg-paramo-100 text-paramo-700 px-2 py-1 rounded-full flex items-center gap-1"><ShieldCheck className="w-3.5 h-3.5" /> Admin</span>}
              </h1>
              <div className="flex flex-wrap items-center gap-3 text-sm text-mist-600 mt-1">
                <span className="flex items-center gap-1"><MapPin className="w-4 h-4" /> {profile.region || "Sin región"}</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><BookOpen className="w-4 h-4" /> {progress?.length || 0} lecciones</span>
                <span className="hidden sm:inline">•</span>
                <span className="flex items-center gap-1"><Users className="w-4 h-4" /> {followers?.length || 0} seguidores</span>
              </div>
            </div>
            {!isMe && user && (
              <div className="pb-2">
                <FollowButton targetId={params.id} initialFollowing={isFollowing} currentUserId={user.id} />
              </div>
            )}
          </div>
        </div>

        <div>
          <h2 className="text-lg font-bold text-paramo-900 mb-4 flex items-center gap-2"><MessageSquare className="w-5 h-5 text-paramo-600" /> Publicaciones</h2>
          <div className="space-y-4">
            {(!posts || posts.length === 0) ? (
              <div className="bg-white rounded-2xl p-8 border border-dashed border-mist-300 text-center">
                <p className="text-mist-500">Este usuario aún no tiene publicaciones visibles.</p>
              </div>
            ) : (
              (posts as PostWithAuthor[]).map((post) => (
                <PostCard key={post.id} post={post} currentUser={user ? { id: user.id, role: myProfile?.role, avatarUrl: myProfile?.avatar_url } : null} />
              ))
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
