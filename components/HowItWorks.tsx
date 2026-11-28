const STEPS = [
  {
    num: "01",
    title: "Inscríbete",
    desc: "Únete a la comunidad y define tu vereda o territorio de monitoreo.",
  },
  {
    num: "02",
    title: "Aprende",
    desc: "Completa las rutas del aula y certifícate en los protocolos de monitoreo.",
  },
  {
    num: "03",
    title: "Monitorea",
    desc: "Sal al páramo, registra observaciones y consulta tus sensores en vivo.",
  },
  {
    num: "04",
    title: "Actúa",
    desc: "Comparte hallazgos, activa alertas y coordina acciones de conservación.",
  },
];

export function HowItWorks() {
  return (
    <section
      id="monitoreo"
      className="relative py-20 sm:py-28 bg-gradient-to-b from-mist-50 to-paramo-50"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl mx-auto text-center mb-14">
          <p className="text-xs sm:text-sm font-semibold uppercase tracking-wider text-paramo-600 mb-3">
            Cómo funciona
          </p>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-paramo-900 text-balance">
            Cuatro pasos para monitorear tu páramo
          </h2>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {STEPS.map((step) => (
            <div
              key={step.num}
              className="relative bg-white rounded-2xl p-6 border border-mist-200 hover:shadow-lg hover:-translate-y-1 transition-all"
            >
              <span className="inline-block text-4xl font-black text-paramo-200 leading-none">
                {step.num}
              </span>
              <h3 className="mt-4 text-lg font-bold text-paramo-900">
                {step.title}
              </h3>
              <p className="mt-2 text-sm text-mist-600 leading-relaxed">
                {step.desc}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
