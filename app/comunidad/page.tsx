import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { PostForm } from "@/components/PostForm";
import { MessageSquare, AlertTriangle, ShieldAlert, Info, User, LogIn } from "lucide-react";

const ALERT_STYLES: Record<string, any> = {
  critical: { bg: "bg-red-50", border: "border-red-200", text: "text-red-800", icon: ShieldAlert, iconColor: "text-red-600" },
  warning: { bg: "bg-amber-50", border: "border-amber-200", text: "text-amber-800", icon: AlertTriangle, iconColor: "text-amber-600" },
  info: { bg: "bg-blue-50", border: "border-blue-200", text: "text-blue-800", icon: Info, iconColor: "text-blue-600" },
};

export default async function ComunidadPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  
  let profile = null;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region").eq("id", user.id).single();
    profile = data;
  }
  
  const [{ data: posts }, { data: alerts }] = await Promise.all([
    supabase.from("posts").select("*, profiles(full_name)").order("created_at", { ascending: false }),
    supabase.from("alerts").select("*").order("created_at", { ascending: false }).limit(3),
  ]);

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={user ? { email: user.email!, fullName: profile?.full_name, region: profile?.region } : null} />
      
      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="mb-8">
          <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900">Comunidad</h1>
          <p className="mt-2 text-mist-600">Comparte saberes, coordina acciones y mantente alerta.</p>
        </div>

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
                    <span className="text-xs opacity-70 mt-1 block">{new Date(alert.created_at).toLocaleString('es-CO')}</span>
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
              {user ? (
                <PostForm />
              ) : (
                <div className="text-center py-6">
                  <p className="text-sm text-mist-600 mb-4">Debes iniciar sesión para publicar.</p>
                  <Link href="/login" className="inline-flex items-center justify-center gap-2 w-full px-4 py-2.5 bg-paramo-700 text-white font-semibold rounded-lg hover:bg-paramo-800 transition">
                    <LogIn className="w-4 h-4" /> Iniciar Sesión
                  </Link>
                </div>
              )}
            </div>
          </div>
          
          <div className="md:col-span-2 space-y-4">
            {(!posts || posts.length === 0) ? (
              <div className="p-10 text-center bg-white rounded-2xl border border-dashed border-mist-300">
                <MessageSquare className="w-10 h-10 text-mist-400 mx-auto mb-3" />
                <p className="text-mist-600">Aun no hay conversaciones.</p>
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
