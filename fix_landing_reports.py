import os

FILES = {}

# 1. Crear el nuevo componente para la sección de denuncias
FILES["components/ReportCTA.tsx"] = r'''import Link from "next/link";
import { ShieldAlert, Lock, CheckCircle2, ArrowRight } from "lucide-react";

export function ReportCTA({ user }: { user: any }) {
  // Si hay usuario, lo mandamos a la comunidad. Si no, al login (y de ahí a la comunidad)
  const targetUrl = user ? "/comunidad" : "/login?redirectTo=/comunidad";

  return (
    <section className="relative py-20 bg-paramo-900 overflow-hidden">
      {/* Fondos decorativos */}
      <div className="absolute top-0 right-0 w-96 h-96 bg-red-500/10 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2" />
      <div className="absolute bottom-0 left-0 w-96 h-96 bg-paramo-500/20 rounded-full blur-3xl translate-y-1/2 -translate-x-1/2" />

      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="bg-white/5 backdrop-blur-lg border border-white/10 rounded-3xl p-8 sm:p-12 lg:p-16 flex flex-col lg:flex-row items-center gap-10">
          
          <div className="flex-1 text-center lg:text-left">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-red-500/20 text-red-300 text-sm font-semibold mb-6">
              <ShieldAlert className="w-4 h-4" /> Canal de Denuncias
            </div>
            
            <h2 className="text-3xl sm:text-4xl font-bold text-white text-balance leading-tight">
              ¿Conoces una amenaza contra tu territorio? <br className="hidden lg:block" />
              <span className="text-amber-400">Denuncia de forma segura y anónima.</span>
            </h2>
            
            <p className="mt-4 text-mist-300 text-base sm:text-lg max-w-2xl text-balance">
              Nuestra plataforma protege tu identidad. Puedes reportar minería ilegal, tala o cualquier riesgo ecológico con total reserva.
            </p>

            <div className="mt-8 flex flex-col sm:flex-row gap-4 justify-center lg:justify-start">
              <Link
                href={targetUrl}
                className="group inline-flex items-center justify-center gap-2 px-8 py-4 bg-red-600 hover:bg-red-700 text-white font-bold rounded-xl shadow-lg shadow-red-600/30 transition-all hover:-translate-y-0.5 hover:shadow-xl"
              >
                Hacer una denuncia {user ? "en el foro" : "anónima"}
                <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </Link>
            </div>
          </div>

          <div className="flex-1 w-full max-w-md">
            <div className="bg-white/10 rounded-2xl p-6 border border-white/10 space-y-4">
              <div className="flex items-start gap-3">
                <Lock className="w-6 h-6 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <h3 className="text-white font-semibold">Privacidad garantizada</h3>
                  <p className="text-sm text-mist-400 mt-1">Tu nombre real solo lo verán los moderadores, el público verá "Denuncia Anónima".</p>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <CheckCircle2 className="w-6 h-6 text-amber-400 shrink-0 mt-0.5" />
                <div>
                  <h3 className="text-white font-semibold">Respaldo de evidencia</h3>
                  <p className="text-sm text-mist-400 mt-1">Adjunta fotos, videos o documentos que sustenten tu reporte.</p>
                </div>
              </div>
            </div>
          </div>

        </div>
      </div>
    </section>
  );
}
'''

# 2. Actualizar la página de inicio para incluir la sección
FILES["app/page.tsx"] = r'''import { Navbar } from "@/components/Navbar";
import { Hero } from "@/components/Hero";
import { Pillars } from "@/components/Pillars";
import { HowItWorks } from "@/components/HowItWorks";
import { Footer } from "@/components/Footer";
import { ReportCTA } from "@/components/ReportCTA";
import { createClient } from "@/lib/supabase/server";

export default async function Home() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();

  return (
    <main className="min-h-screen bg-mist-50">
      <Navbar user={user ? { email: user.email! } : null} />
      <Hero />
      <Pillars />
      <ReportCTA user={user} />
      <HowItWorks />
      <Footer />
    </main>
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

print("\nListo. Sección de Denuncias agregada al inicio.")
