import Link from "next/link";
import { Mountain, Heart } from "lucide-react";

export function Footer() {
  return (
    <footer className="bg-paramo-900 text-mist-300">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid md:grid-cols-3 gap-8">
          <div>
            <div className="flex items-center gap-2 mb-4">
              <span className="inline-flex items-center justify-center w-9 h-9 rounded-lg bg-paramo-700 text-white">
                <Mountain className="w-5 h-5" />
              </span>
              <div className="flex flex-col leading-tight">
                <span className="font-bold text-white text-sm">Escuela de Monitoreo Comunitario</span>
                <span className="text-[10px] text-mist-400 uppercase tracking-wide">
                  Comunitaria
                </span>
              </div>
            </div>
            <p className="text-sm text-mist-400 max-w-xs">
              Formación, monitoreo participativo y datos abiertos para la
              protección de los páramos colombianos.
            </p>
          </div>

          <div>
            <h4 className="text-white font-semibold mb-3 text-sm">Plataforma</h4>
            <ul className="space-y-2 text-sm">
              <li><Link href="#aula" className="hover:text-white transition">Aula</Link></li>
              <li><Link href="#monitoreo" className="hover:text-white transition">Monitoreo</Link></li>
              <li><Link href="#comunidad" className="hover:text-white transition">Comunidad</Link></li>
            </ul>
          </div>

          <div>
            <h4 className="text-white font-semibold mb-3 text-sm">Aliados</h4>
            <ul className="space-y-2 text-sm text-mist-400">
              <li>IDEAM · SiB Colombia</li>
              <li>Instituciones educativas</li>
              <li>Organizaciones comunitarias</li>
            </ul>
          </div>
        </div>

        <div className="mt-10 pt-6 border-t border-paramo-800 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-mist-500">
          <p>© {new Date().getFullYear()} Escuela de Monitoreo Comunitario</p>
          <p className="flex items-center gap-1">
            Hecho con <Heart className="w-3 h-3 text-amber-400 fill-amber-400" /> por comunidades del páramo
          </p>
        </div>
      </div>
    </footer>
  );
}
