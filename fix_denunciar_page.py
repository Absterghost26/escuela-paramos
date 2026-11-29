with open("app/comunidad/denunciar/page.tsx", "w", encoding="utf-8") as f:
    f.write(r'''import { redirect } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { ReportForm } from "@/components/ReportForm";
import { ArrowLeft, ShieldAlert } from "lucide-react";

export default async function DenunciarPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login?redirectTo=/comunidad/denunciar");

  const { data: profile } = await supabase
    .from("profiles")
    .select("full_name, region, phone, role, avatar_url")
    .eq("id", user.id)
    .single();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar 
        user={{ 
          email: user.email!, 
          fullName: profile?.full_name, 
          region: profile?.region, 
          role: profile?.role, 
          avatarUrl: profile?.avatar_url 
        }} 
      />
      
      <main className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link href="/comunidad?tab=denuncias" className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6 transition">
          <ArrowLeft className="w-4 h-4" /> Volver a Comunidad
        </Link>
        
        <div className="bg-white rounded-2xl border-2 border-red-100 shadow-sm p-6 sm:p-8">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center">
              <ShieldAlert className="w-6 h-6 text-red-600" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-paramo-900">Canal de Denuncias</h1>
              <p className="text-sm text-mist-600">Esta información será revisada por moderadores.</p>
            </div>
          </div>
          <ReportForm phone={profile?.phone || ""} />
        </div>
      </main>
    </div>
  );
}
''')
print("[OK] Archivo app/comunidad/denunciar/page.tsx reescrito y arreglado.")
