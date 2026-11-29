import Link from "next/link";
import { Mountain, ArrowLeft } from "lucide-react";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen grid lg:grid-cols-2">
      <div className="relative hidden lg:flex flex-col justify-between overflow-hidden bg-gradient-to-br from-paramo-700 via-paramo-800 to-paramo-950 p-10 text-white">
        <div className="absolute top-20 -right-20 w-96 h-96 rounded-full bg-paramo-500/20 blur-3xl" />
        <div className="absolute bottom-20 -left-20 w-96 h-96 rounded-full bg-amber-400/10 blur-3xl" />

        <Link href="/" className="relative flex items-center gap-2 group w-fit">
          <span className="inline-flex items-center justify-center w-10 h-10 rounded-xl bg-white/10 backdrop-blur border border-white/20 group-hover:bg-white/20 transition">
            <Mountain className="w-5 h-5" />
          </span>
          <div className="flex flex-col leading-tight">
            <span className="font-bold text-sm">Escuela de Monitoreo Comunitario</span>
            <span className="text-[10px] text-mist-300 uppercase tracking-wide">
              Comunitaria
            </span>
          </div>
        </Link>

        <div className="relative max-w-md">
          <h2 className="text-4xl font-bold leading-tight text-balance">
            Aprende a leer el paramo.
            <br />
            <span className="text-amber-300">Cuida el agua.</span>
          </h2>
          <p className="mt-4 text-paramo-100/80 text-balance">
            Formacion, monitoreo participativo y comunidad para proteger los
            ecosistemas que nos dan la vida.
          </p>

          <div className="mt-8 flex items-center gap-4">
            <div className="flex -space-x-2">
              <span className="w-9 h-9 rounded-full bg-amber-400 border-2 border-paramo-800" />
              <span className="w-9 h-9 rounded-full bg-emerald-400 border-2 border-paramo-800" />
              <span className="w-9 h-9 rounded-full bg-cyan-400 border-2 border-paramo-800" />
              <span className="w-9 h-9 rounded-full bg-white/20 border-2 border-paramo-800 flex items-center justify-center text-xs font-semibold">
                +120
              </span>
            </div>
            <span className="text-sm text-paramo-100">
              monitores activos en todo el pais
            </span>
          </div>
        </div>

        <p className="relative text-xs text-paramo-200/60">
          Escuela de Monitoreo Comunitario
        </p>
      </div>

      <div className="flex flex-col justify-center p-6 sm:p-10 bg-mist-50">
        <div className="w-full max-w-md mx-auto">
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-8 transition"
          >
            <ArrowLeft className="w-4 h-4" /> Volver al inicio
          </Link>
          {children}
        </div>
      </div>
    </div>
  );
}
