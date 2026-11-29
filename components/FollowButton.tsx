"use client";
import { useState } from "react";
import { createClient } from "@/lib/supabase/client";
import { UserPlus, UserMinus } from "lucide-react";

export function FollowButton({ targetId, initialFollowing, currentUserId }: { targetId: string, initialFollowing: boolean, currentUserId: string }) {
  const [following, setFollowing] = useState(initialFollowing);
  const [loading, setLoading] = useState(false);
  const supabase = createClient();

  async function toggleFollow() {
    setLoading(true);
    if (following) {
      await supabase.from("follows").delete().eq("follower_id", currentUserId).eq("following_id", targetId);
      setFollowing(false);
    } else {
      await supabase.from("follows").insert({ follower_id: currentUserId, following_id: targetId });
      setFollowing(true);
    }
    setLoading(false);
  }

  return (
    <button onClick={toggleFollow} disabled={loading} className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-semibold transition ${following ? "bg-mist-200 text-mist-700 hover:bg-mist-300" : "bg-paramo-700 text-white hover:bg-paramo-800 shadow-md shadow-paramo-700/20"}`}>
      {following ? <UserMinus className="w-4 h-4" /> : <UserPlus className="w-4 h-4" />}
      {loading ? "Cargando..." : following ? "Siguiendo" : "Seguir"}
    </button>
  );
}
