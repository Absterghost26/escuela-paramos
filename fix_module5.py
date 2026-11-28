import os

FILES = {}

FILES["components/AppNavbar.tsx"] = r'''"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Mountain, BookOpen, MapPin, LogOut, Menu, X, Activity, MessageSquare } from "lucide-react";
import { logoutAction } from "@/app/(auth)/actions";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/aula", label: "Aula" },
  { href: "/cuaderno", label: "Cuaderno" },
  { href: "/sensores", label: "Sensores" },
  { href: "/comunidad", label: "Comunidad" },
];

export function AppNavbar({ user }: { user: { email: string; fullName?: string | null; region?: string | null } }) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className="sticky top-0 inset-x-0 z-40 bg-white/85 backdrop-blur-lg border-b border-mist-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link href="/aula" className="flex items-center gap-2 group">
            <span className="inline-flex items-center justify-center w-9 h-9 rounded-lg bg-gradient-to-br from-paramo-500 to-paramo-700 text-white shadow-md shadow-paramo-600/20 group-hover:scale-105 transition-transform">
              <Mountain className="w-4 h-4" />
            </span>
            <span className="font-bold text-paramo-900 text-sm hidden sm:inline">Escuela Viva</span>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {LINKS.map((link) => {
              const active = pathname.startsWith(link.href);
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={cn(
                    "px-3 py-2 text-sm font-medium rounded-lg transition-colors",
                    active ? "bg-paramo-50 text-paramo-800" : "text-mist-700 hover:text-paramo-700 hover:bg-mist-100"
                  )}
                >
                  {link.label}
                </Link>
              );
            })}
          </nav>

          <div className="flex items-center gap-2">
            <div className="relative">
              <button onClick={() => setMenuOpen(!menuOpen)} className="flex items-center gap-2 px-2 py-1.5 rounded-lg hover:bg-mist-100 transition">
                <span className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-paramo-100 text-paramo-700 text-sm font-bold">
                  {user.fullName?.[0]?.toUpperCase() || user.email[0].toUpperCase()}
                </span>
                <span className="hidden sm:block text-sm font-medium text-mist-800 max-w-[140px] truncate">
                  {user.fullName || user.email}
                </span>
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
                    <button onClick={() => logoutAction()} className="w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 flex items-center gap-2 transition">
                      <LogOut className="w-4 h-4" /> Cerrar sesion
                    </button>
                  </div>
                </>
              )}
            </div>

            <button onClick={() => setOpen(!open)} className="md:hidden p-2 rounded-lg text-mist-700 hover:bg-mist-100" aria-label="Menu">
              {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {open && (
          <nav className="md:hidden pb-3 space-y-1">
            {LINKS.map((link) => (
              <Link key={link.href} href={link.href} onClick={() => setOpen(false)}
                className={cn("block px-3 py-2 text-sm font-medium rounded-lg", pathname.startsWith(link.href) ? "bg-paramo-50 text-paramo-800" : "text-mist-700 hover:bg-mist-100")}>
                {link.label}
              </Link>
            ))}
          </nav>
        )}
      </div>
    </header>
  );
}
'''

FILES["app/comunidad/actions.ts"] = r'''"use server";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export async function createPost(_prev: any, formData: FormData) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  
  const title = String(formData.get("title"));
  const content = String(formData.get("content"));
  
  const { data, error } = await supabase.from("posts").insert({ author_id: user.id, title, content }).select("id").single();
  if (error) return { error: error.message };
  
  revalidatePath("/comunidad");
  redirect(`/comunidad/${data.id}`);
}

export async function createComment(_prev: any, formData: FormData) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };
  
  const postId = String(formData.get("postId"));
  const content = String(formData.get("content"));
  
  const { error } = await supabase.from("comments").insert({ post_id: postId, author_id: user.id, content });
  if (error) return { error: error.message };
  
  revalidatePath(`/comunidad/${postId}`);
  return { error: null };
}
'''

FILES["components/PostForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { createPost } from "@/app/comunidad/actions";
import { Loader2, AlertCircle } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl transition disabled:opacity-50">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Publicar en la comunidad"}
    </button>
  );
}

export function PostForm() {
  const [state, formAction] = useFormState(createPost, { error: null });
  return (
    <form action={formAction} className="space-y-4">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}
      <input name="title" required placeholder="Titulo de tu publicacion" className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none" />
      <textarea name="content" required rows={4} placeholder="Comparte un saber, una pregunta o coordina una actividad..." className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none resize-none" />
      <SubmitBtn />
    </form>
  );
}
'''

FILES["components/CommentForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { createComment } from "@/app/comunidad/actions";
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
  const [state, formAction] = useFormState(createComment, { error: null });
  return (
    <form action={formAction} className="mt-6 flex gap-3 items-start">
      <input type="hidden" name="postId" value={postId} />
      <textarea name="content" required rows={2} placeholder="Escribe una respuesta..." className="flex-1 px-4 py-3 bg-white border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none resize-none" />
      <SubmitBtn />
    </form>
  );
}
'''

FILES["app/comunidad/page.tsx"] = r'''import { redirect } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostForm } from "@/components/PostForm";
import { MessageSquare, AlertTriangle, ShieldAlert, Info, User } from "lucide-react";

const ALERT_STYLES: Record<string, any> = {
  critical: { bg: "bg-red-50", border: "border-red-200", text: "text-red-800", icon: ShieldAlert, iconColor: "text-red-600" },
  warning: { bg: "bg-amber-50", border: "border-amber-200", text: "text-amber-800", icon: AlertTriangle, iconColor: "text-amber-600" },
  info: { bg: "bg-blue-50", border: "border-blue-200", text: "text-blue-800", icon: Info, iconColor: "text-blue-600" },
};

export default async function ComunidadPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");
  
  const [{ data: profile }, { data: posts }, { data: alerts }] = await Promise.all([
    supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
    supabase.from("posts").select("*, profiles(full_name)").order("created_at", { ascending: false }),
    supabase.from("alerts").select("*").order("created_at", { ascending: false }).limit(3),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region }} />
      
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-8">
          <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900">Comunidad</h1>
          <p className="mt-2 text-mist-600">Comparte saberes, coordina acciones y mantente alerta.</p>
        </div>

        {/* Alertas Recientes */}
        {alerts && alerts.length > 0 && (
          <div className="mb-8 space-y-3">
            <h2 className="text-lg font-bold text-paramo-900 mb-3">Centro de Alertas</h2>
            {alerts.map(alert => {
              const style = ALERT_STYLES[alert.severity] || ALERT_STYLES.info;
              const Icon = style.icon;
              return (
                <div key={alert.id} className={`flex items-start gap-4 p-4 rounded-xl border ${style.bg} ${style.border} ${style.text}`}>
                  <Icon className={`w-5 h-5 mt-0.5 shrink-0 ${style.iconColor}`} />
                  <div>
                    <h3 className="font-bold">{alert.title}</h3>
                    <p className="text-sm mt-0.5">{alert.message}</p>
                    <span className="text-xs opacity-70 mt-1 block">
                      {new Date(alert.created_at).toLocaleString('es-CO')}
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        )}

        <div className="grid md:grid-cols-3 gap-8">
          <div className="md:col-span-1">
            <div className="bg-white rounded-2xl p-6 border border-mist-200 shadow-sm sticky top-24">
              <h2 className="text-lg font-bold text-paramo-900 mb-4">Nueva publicación</h2>
              <PostForm />
            </div>
          </div>
          
          <div className="md:col-span-2 space-y-4">
            {(!posts || posts.length === 0) ? (
              <div className="p-10 text-center bg-white rounded-2xl border border-dashed border-mist-300">
                <MessageSquare className="w-10 h-10 text-mist-400 mx-auto mb-3" />
                <p className="text-mist-600">Aun no hay conversaciones. ¡Inicia la primera!</p>
              </div>
            ) : (
              posts.map(post => (
                <Link key={post.id} href={`/comunidad/${post.id}`} className="block bg-white rounded-2xl p-6 border border-mist-200 hover:border-paramo-400 hover:shadow-md transition group">
                  <h3 className="text-xl font-bold text-paramo-900 group-hover:text-paramo-700">{post.title}</h3>
                  <p className="mt-2 text-sm text-mist-600 line-clamp-3">{post.content}</p>
                  <div className="mt-4 flex items-center gap-2 text-xs text-mist-500">
                    <User className="w-3.5 h-3.5" />
                    <span className="font-medium text-paramo-800">{(post.profiles as any)?.full_name || "Monitor"}</span>
                    <span>•</span>
                    <span>{new Date(post.created_at).toLocaleDateString('es-CO')}</span>
                  </div>
                </Link>
              ))
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
'''

FILES["app/comunidad/[id]/page.tsx"] = r'''import { notFound, redirect } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, MessageSquare, User } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { CommentForm } from "@/components/CommentForm";

export default async function PostDetailPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: post }, { data: comments }] = await Promise.all([
    supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
    supabase.from("posts").select("*, profiles(full_name)").eq("id", params.id).single(),
    supabase.from("comments").select("*, profiles(full_name)").eq("post_id", params.id).order("created_at", { ascending: true }),
  ]);

  if (!post) notFound();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region }} />
      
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
          <div className="mt-6 text-mist-700 leading-relaxed whitespace-pre-line">
            {post.content}
          </div>
        </article>

        <div className="mt-8">
          <h2 className="text-lg font-bold text-paramo-900 mb-4 flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-paramo-600" /> 
            Respuestas ({(comments || []).length})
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
            <CommentForm postId={post.id} />
          </div>
        </div>
      </main>
    </div>
  );
}
'''

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")

print("\nListo. Modulo 5 creado.")
