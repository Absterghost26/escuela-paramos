import { BookOpen, Activity, Users, ArrowUpRight } from "lucide-react";

const PILLARS = [
  {
    icon: BookOpen,
    title: "Aula Viva",
    description:
      "Rutas de aprendizaje sobre ecología, hidrología y legislación del páramo. Aprende a tu ritmo y certifícate como monitor comunitario.",
    iconClass:
      "bg-paramo-100 text-paramo-700 group-hover:bg-paramo-600 group-hover:text-white",
    cardClass: "hover:border-paramo-400",
  },
  {
    icon: Activity,
    title: "Monitoreo Participativo",
    description:
      "Registra observaciones en campo, consulta datos de sensores en tiempo real y visualiza el estado del ecosistema en mapas interactivos.",
    iconClass:
      "bg-cyan-100 text-cyan-700 group-hover:bg-cyan-600 group-hover:text-white",
    cardClass: "hover:border-cyan-400",
  },
  {
    icon: Users,
    title: "Comunidad",
    description:
      "Conecta con otros monitores, comparte saberes locales y coordina acciones de conservación con tu vereda y organizaciones aliadas.",
    iconClass:
      "bg-amber-100 text-amber-700 group-hover:bg-amber-500 group-hover:text-white",
    cardClass: "hover:border-amber-400",
  },
];

export function Pillars() {
  return (
    <section id="nosotros" className="relative py-20 sm:py-28 bg-mist-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl mx-auto text-center mb-14">
          <p className="text-xs sm:text-sm font-semibold uppercase tracking-wider text-paramo-600 mb-3">
            Tres pilares
          </p>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-paramo-900 text-balance">
            Una escuela, un territorio, una comunidad
          </h2>
          <p className="mt-4 text-mist-600 text-base sm:text-lg text-balance">
            Formación, datos y organización se entrelazan para que cada monitor
            pueda cuidar el páramo con conocimiento y evidencia.
          </p>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          {PILLARS.map((pillar) => {
            const Icon = pillar.icon;
            return (
              <div
                key={pillar.title}
                className={`group relative bg-white rounded-2xl p-6 sm:p-8 border border-mist-200 ${pillar.cardClass} transition-all duration-300 hover:shadow-xl hover:-translate-y-1`}
              >
                <div
                  className={`w-12 h-12 rounded-xl flex items-center justify-center mb-5 transition-all duration-300 ${pillar.iconClass}`}
                >
                  <Icon className="w-6 h-6" />
                </div>
                <h3 className="text-xl font-bold text-paramo-900 mb-3">
                  {pillar.title}
                </h3>
                <p className="text-mist-600 leading-relaxed text-sm sm:text-base">
                  {pillar.description}
                </p>
                <div className="mt-6 inline-flex items-center gap-1.5 text-sm font-semibold text-paramo-700 group-hover:gap-2.5 transition-all">
                  Explorar
                  <ArrowUpRight className="w-4 h-4" />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
