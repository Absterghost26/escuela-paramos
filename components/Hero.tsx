"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  ChevronDown,
  Droplets,
  Thermometer,
  Activity,
} from "lucide-react";
import { cn } from "@/lib/utils";

export function Hero() {
  const [scrollY, setScrollY] = useState(0);
  const [sensor, setSensor] = useState({ temp: 8.4, hum: 87, ph: 6.8 });
  const [tick, setTick] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrollY(window.scrollY);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    const id = setInterval(() => {
      setSensor({
        temp: +(7 + Math.random() * 3).toFixed(1),
        hum: Math.round(80 + Math.random() * 15),
        ph: +(6.5 + Math.random() * 0.8).toFixed(1),
      });
      setTick((t) => !t);
    }, 2500);
    return () => clearInterval(id);
  }, []);

  return (
    <section className="relative min-h-screen overflow-hidden bg-gradient-to-b from-[#c7dff0] via-[#e6f0f7] to-[#f6f8f9]">
      <div className="absolute top-0 right-1/4 w-[600px] h-[600px] bg-amber-100/40 rounded-full blur-3xl -translate-y-1/2" />
      <div className="absolute top-20 left-10 w-80 h-80 bg-paramo-200/30 rounded-full blur-3xl" />

      <div
        className="absolute top-32 right-[15%] w-24 h-24 rounded-full bg-gradient-to-br from-amber-200 to-orange-300 blur-sm opacity-70"
        style={{ transform: `translateY(${scrollY * 0.05}px)` }}
      />

      <div className="absolute top-40 left-[10%] w-32 h-10 bg-white/60 rounded-full blur-md animate-float-slow" />
      <div className="absolute top-52 right-[25%] w-40 h-12 bg-white/50 rounded-full blur-md animate-float-slower" />
      <div className="absolute top-24 left-[45%] w-24 h-8 bg-white/40 rounded-full blur-md animate-float-slow" />

      <div className="absolute bottom-0 inset-x-0 h-[60vh] pointer-events-none">
        <svg
          className="absolute bottom-0 inset-x-0 w-full h-full"
          viewBox="0 0 1440 500"
          preserveAspectRatio="none"
          style={{ transform: `translateY(${scrollY * 0.05}px)` }}
        >
          <path
            fill="#a8c4d4"
            opacity="0.55"
            d="M0,320 L180,220 L320,280 L480,180 L640,260 L800,160 L980,240 L1140,200 L1280,260 L1440,220 L1440,500 L0,500 Z"
          />
        </svg>
        <svg
          className="absolute bottom-0 inset-x-0 w-full h-full"
          viewBox="0 0 1440 500"
          preserveAspectRatio="none"
          style={{ transform: `translateY(${scrollY * 0.12}px)` }}
        >
          <path
            fill="#7da5b8"
            opacity="0.7"
            d="M0,380 L200,300 L380,340 L560,260 L740,320 L920,240 L1100,300 L1280,260 L1440,320 L1440,500 L0,500 Z"
          />
        </svg>
        <svg
          className="absolute bottom-0 inset-x-0 w-full h-full"
          viewBox="0 0 1440 500"
          preserveAspectRatio="none"
          style={{ transform: `translateY(${scrollY * 0.22}px)` }}
        >
          <path
            fill="#3f5161"
            d="M0,440 L160,380 L340,420 L520,340 L700,400 L880,320 L1060,380 L1240,340 L1440,400 L1440,500 L0,500 Z"
          />
        </svg>
      </div>

      <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-32 pb-20 lg:pt-40">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="animate-fade-up">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white/70 backdrop-blur border border-paramo-200 text-paramo-800 text-xs sm:text-sm font-medium shadow-sm">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-paramo-500 opacity-75" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-paramo-600" />
              </span>
              Plataforma de monitoreo comunitario
            </div>

            <h1 className="mt-6 text-4xl sm:text-5xl lg:text-6xl font-bold text-paramo-900 text-balance leading-tight">
              Los páramos nos <span className="text-paramo-600">escuchan</span>.
              <br />
              Aprendamos a{" "}
              <span className="relative inline-block">
                <span className="relative z-10">leerlos</span>
                <span className="absolute inset-x-0 bottom-1 h-3 bg-amber-300/60 -z-0 rounded-sm" />
              </span>
              .
            </h1>

            <p className="mt-6 text-base sm:text-lg text-mist-700 max-w-xl text-balance">
              Una escuela viva para comunidades que cuidan el agua. Formación,
              monitoreo participativo y datos en tiempo real para proteger
              nuestros páramos colombianos.
            </p>

            <div className="mt-8 flex flex-col sm:flex-row gap-3">
              <Link
                href="#empezar"
                className="group inline-flex items-center justify-center gap-2 px-6 py-3.5 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl shadow-lg shadow-paramo-700/30 transition-all hover:-translate-y-0.5 hover:shadow-xl"
              >
                Empezar a aprender
                <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
              </Link>
              <Link
                href="#monitoreo"
                className="inline-flex items-center justify-center gap-2 px-6 py-3.5 bg-white/80 backdrop-blur hover:bg-white text-paramo-800 font-semibold rounded-xl border border-paramo-200 transition-all"
              >
                Ver monitoreo en vivo
              </Link>
            </div>

            <div className="mt-10 flex items-center gap-6 text-sm text-mist-600">
              <div className="flex items-center gap-2">
                <div className="flex -space-x-2">
                  <span className="w-7 h-7 rounded-full bg-paramo-400 border-2 border-white" />
                  <span className="w-7 h-7 rounded-full bg-amber-400 border-2 border-white" />
                  <span className="w-7 h-7 rounded-full bg-emerald-400 border-2 border-white" />
                </div>
                <span>+120 monitores activos</span>
              </div>
            </div>
          </div>

          <div className="relative lg:justify-self-end w-full max-w-md mx-auto lg:mx-0">
            <div className="absolute -top-4 -left-4 z-20 px-3 py-2 bg-white rounded-xl shadow-lg border border-mist-200 flex items-center gap-2 animate-float-slow">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-2 w-2 rounded-full bg-emerald-400 opacity-75" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
              </span>
              <span className="text-xs font-semibold text-mist-700">EN VIVO</span>
            </div>

            <div className="relative bg-white/90 backdrop-blur-xl rounded-2xl border border-mist-200 shadow-2xl shadow-paramo-900/10 p-6">
              <div className="flex items-center justify-between mb-5">
                <div>
                  <p className="text-xs text-mist-500 uppercase tracking-wider">
                    Sensor · Páramo de Santurbán
                  </p>
                  <h3 className="text-lg font-bold text-paramo-900 mt-1">
                    Estación El Roble
                  </h3>
                </div>
                <div className="w-10 h-10 rounded-xl bg-paramo-100 flex items-center justify-center">
                  <Activity className="w-5 h-5 text-paramo-600" />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div className="p-3 rounded-xl bg-gradient-to-br from-blue-50 to-blue-100/50 border border-blue-200/50">
                  <Thermometer className="w-4 h-4 text-blue-600 mb-2" />
                  <p className="text-xs text-mist-600">Temperatura</p>
                  <p
                    className={cn(
                      "text-xl font-bold text-blue-700 tabular-nums transition-transform duration-500",
                      tick && "scale-110"
                    )}
                  >
                    {sensor.temp}°C
                  </p>
                </div>
                <div className="p-3 rounded-xl bg-gradient-to-br from-cyan-50 to-cyan-100/50 border border-cyan-200/50">
                  <Droplets className="w-4 h-4 text-cyan-600 mb-2" />
                  <p className="text-xs text-mist-600">Humedad</p>
                  <p
                    className={cn(
                      "text-xl font-bold text-cyan-700 tabular-nums transition-transform duration-500",
                      tick && "scale-110"
                    )}
                  >
                    {sensor.hum}%
                  </p>
                </div>
                <div className="p-3 rounded-xl bg-gradient-to-br from-emerald-50 to-emerald-100/50 border border-emerald-200/50">
                  <Activity className="w-4 h-4 text-emerald-600 mb-2" />
                  <p className="text-xs text-mist-600">pH agua</p>
                  <p
                    className={cn(
                      "text-xl font-bold text-emerald-700 tabular-nums transition-transform duration-500",
                      tick && "scale-110"
                    )}
                  >
                    {sensor.ph}
                  </p>
                </div>
              </div>

              <div className="mt-4 pt-4 border-t border-mist-200 flex items-center justify-between text-xs text-mist-500">
                <span>Última lectura: hace 2s</span>
                <span className="text-emerald-600 font-semibold">● Conectado</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="absolute bottom-6 left-1/2 -translate-x-1/2 z-10 flex flex-col items-center text-mist-600 animate-pulse-soft">
        <span className="text-xs uppercase tracking-widest mb-2">Descubre más</span>
        <ChevronDown className="w-5 h-5" />
      </div>
    </section>
  );
}
