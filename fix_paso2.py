import os

FILES = {}

# 1. Componente para subir avatar
FILES["components/AvatarUpload.tsx"] = r'''"use client";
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
'''

# 2. PostCard con menú de opciones (Editar/Eliminar)
FILES["components/PostCard.tsx"] = r'''"use client";
import Link from "next/link";
import { User, ShieldAlert, Camera, MoreVertical, Trash2, Edit } from "lucide-react";
import { useState } from "react";
import { removePost } from "@/app/comunidad/actions";
import { useRouter } from "next/navigation";

export type PostWithAuthor = {
  id: string; title: string; content: string; created_at: string; is_anonymous: boolean; is_report: boolean; type: string; status: string; author_id: string; attachment_url?: string | null; profiles: { full_name: string | null; avatar_url?: string | null } | null;
};

export function PostCard({ post, currentUser }: { post: PostWithAuthor; currentUser: { id: string; role?: string } | null }) {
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
'''

# 3. Actualizar AppNavbar para mostrar avatar
FILES["components/AppNavbar.tsx"] = r'''"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Mountain, LogOut, Menu, X, User as UserIcon, MapPin, UserCircle, ShieldAlert } from "lucide-react";
import { logoutAction } from "@/app/(auth)/actions";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/aula", label: "Aula" }, { href: "/cuaderno", label: "Cuaderno" }, { href: "/sensores", label: "Sensores" }, { href: "/comunidad", label: "Comunidad" },
];

export function AppNavbar({ user }: { user?: { email: string; fullName?: string | null; region?: string | null; role?: string; avatarUrl?: string | null } | null }) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className="sticky top-0 inset-x-0 z-40 bg-white/85 backdrop-blur-lg border-b border-mist-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link href="/" className="flex items-center gap-2 group">
            <span className="inline-flex items-center justify-center w-9 h-9 rounded-lg bg-gradient-to-br from-paramo-500 to-paramo-700 text-white shadow-md shadow-paramo-600/20 group-hover:scale-105 transition-transform">
              <Mountain className="w-4 h-4" />
            </span>
            <span className="font-bold text-paramo-900 text-sm hidden sm:inline">Escuela</span>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {LINKS.map((link) => {
              const active = pathname.startsWith(link.href);
              return <Link key={link.href} href={link.href} className={cn("px-3 py-2 text-sm font-medium rounded-lg transition-colors", active ? "bg-paramo-50 text-paramo-800" : "text-mist-700 hover:text-paramo-700 hover:bg-mist-100")}>{link.label}</Link>
            })}
          </nav>

          <div className="flex items-center gap-2">
            {user ? (
              <div className="relative">
                <button onClick={() => setMenuOpen(!menuOpen)} className="flex items-center gap-2 px-2 py-1.5 rounded-lg hover:bg-mist-100 transition">
                  <span className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-paramo-100 text-paramo-700 text-sm font-bold overflow-hidden">
                    {user.avatarUrl ? <img src={user.avatarUrl} className="w-full h-full object-cover" /> : (user.fullName?.[0]?.toUpperCase() || user.email[0].toUpperCase())}
                  </span>
                  <span className="hidden sm:block text-sm font-medium text-mist-800 max-w-[140px] truncate">{user.fullName || user.email}</span>
                </button>

                {menuOpen && (
                  <>
                    <div className="fixed inset-0 z-10" onClick={() => setMenuOpen(false)} />
                    <div className="absolute right-0 mt-1 w-56 bg-white rounded-xl shadow-xl border border-mist-200 py-1.5 z-20">
                      <div className="px-3 py-2 border-b border-mist-100">
                        <p className="text-sm font-semibold text-paramo-900 truncate">{user.fullName || "Monitor"}</p>
                        <p className="text-xs text-mist-500 truncate">{user.email}</p>
                      </div>
                      {user.region && (
                        <div className="px-3 py-2 border-b border-mist-100">
                          <p className="text-xs text-mist-500">Region</p>
                          <p className="text-sm text-paramo-700 flex items-center gap-1"><MapPin className="w-3 h-3" /> {user.region}</p>
                        </div>
                      )}
                      {user.role === 'admin' && (
                        <Link href="/admin/denuncias" onClick={() => setMenuOpen(false)} className="w-full text-left px-3 py-2 text-sm text-red-600 font-bold hover:bg-red-50 flex items-center gap-2 transition">
                          <ShieldAlert className="w-4 h-4" /> Moderación
                        </Link>
                      )}
                      <Link href="/perfil" onClick={() => setMenuOpen(false)} className="w-full text-left px-3 py-2 text-sm text-mist-700 hover:bg-mist-50 flex items-center gap-2 transition">
                        <UserCircle className="w-4 h-4" /> Mi Perfil
                      </Link>
                      <button onClick={() => logoutAction()} className="w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 flex items-center gap-2 transition border-t border-mist-100 mt-1">
                        <LogOut className="w-4 h-4" /> Cerrar sesion
                      </button>
                    </div>
                  </>
                )}
              </div>
            ) : (
              <Link href="/login" className="inline-flex items-center gap-2 px-4 py-2 text-sm font-semibold text-white bg-paramo-700 hover:bg-paramo-800 rounded-lg transition">
                <UserIcon className="w-4 h-4" /> Ingresar
              </Link>
            )}
            <button onClick={() => setOpen(!open)} className="md:hidden p-2 rounded-lg text-mist-700 hover:bg-mist-100">
              {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>
        {open && (
          <nav className="md:hidden pb-3 space-y-1">
            {LINKS.map((link) => (
              <Link key={link.href} href={link.href} onClick={() => setOpen(false)} className={cn("block px-3 py-2 text-sm font-medium rounded-lg", pathname.startsWith(link.href) ? "bg-paramo-50 text-paramo-800" : "text-mist-700 hover:bg-mist-100")}>{link.label}</Link>
            ))}
          </nav>
        )}
      </div>
    </header>
  );
}
'''

for path, content in FILES.items():
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    print(f"[OK] {path}")
