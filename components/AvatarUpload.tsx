"use client";
import { useState } from "react";
import { createClient } from "@/lib/supabase/client";
import { Camera, Loader2 } from "lucide-react";
import { useRouter } from "next/navigation";

export function AvatarUpload({ userId, currentUrl, fallbackText }: { userId: string, currentUrl: string | null, fallbackText: string }) {
  const [uploading, setUploading] = useState(false);
  const supabase = createClient();
  const router = useRouter();

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    
    const ext = file.name.split(".").pop();
    const path = `${userId}/${Date.now()}.${ext}`;
    
    const { error } = await supabase.storage.from("avatars").upload(path, file);
    if (error) {
      alert("Error subiendo foto: " + error.message);
      setUploading(false);
      return;
    }
    
    const { data: { publicUrl } } = supabase.storage.from("avatars").getPublicUrl(path);
    await supabase.from("profiles").update({ avatar_url: publicUrl }).eq("id", userId);
    
    setUploading(false);
    router.refresh();
  }

  return (
    <div className="relative group">
      <div className="w-24 h-24 sm:w-32 sm:h-32 rounded-full bg-paramo-100 border-4 border-white shadow-lg flex items-center justify-center overflow-hidden text-4xl sm:text-5xl font-bold text-paramo-700">
        {currentUrl ? (
          <img src={currentUrl} alt="Avatar" className="w-full h-full object-cover" />
        ) : (
          fallbackText
        )}
      </div>
      <label className="absolute bottom-1 right-1 w-8 h-8 bg-paramo-700 text-white rounded-full flex items-center justify-center cursor-pointer shadow-md hover:bg-paramo-800 transition">
        {uploading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Camera className="w-4 h-4" />}
        <input type="file" accept="image/*" onChange={handleUpload} disabled={uploading} className="hidden" />
      </label>
    </div>
  );
}
