import os

FILES = {}

# 1. Arreglar el Hero (botones de inicio)
FILES["components/Hero.tsx"] = r'''"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import {
  ArrowRight, ChevronDown, Droplets, Thermometer, Activity,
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
      <div className="absolute top-32 right-[15%] w-24 h-24 rounded-full bg-gradient-to-br from-amber-200 to-orange-300 blur-sm opacity-70" style={{ transform: `translateY(${scrollY * 0.05}px)` }} />
      <div className="absolute top-40 left-[10%] w-32 h-10 bg-white/60 rounded-full blur-md animate-float-slow" />
      <div className="absolute top-52 right-[25%] w-40 h-12 bg-white/50 rounded-full blur-md animate-float-slower" />
      <div className="absolute top-24 left-[45%] w-24 h-8 bg-white/40 rounded-full blur-md animate-float-slow" />

      <div className="absolute bottom-0 inset-x-0 h-[60vh] pointer-events-none">
        <svg className="absolute bottom-0 inset-x-0 w-full h-full" viewBox="0 0 1440 500" preserveAspectRatio="none" style={{ transform: `translateY(${scrollY * 0.05}px)` }}>
          <path fill="#a8c4d4" opacity="0.55" d="M0,320 L180,220 L320,280 L480,180 L640,260 L800,160 L980,240 L1140,200 L1280,260 L1440,220 L1440,500 L0,500 Z" />
        </svg>
        <svg className="absolute bottom-0 inset-x-0 w-full h-full" viewBox="0 0 1440 500" preserveAspectRatio="none" style={{ transform: `translateY(${scrollY * 0.12}px)` }}>
          <path fill="#7da5b8" opacity="0.7" d="M0,380 L200,300 L380,340 L560,260 L740,320 L920,240 L1100,300 L1280,260 L1440,320 L1440,500 L0,500 Z" />
        </svg>
        <svg className="absolute bottom-0 inset-x-0 w-full h-full" viewBox="0 0 1440 500" preserveAspectRatio="none" style={{ transform: `translateY(${scrollY * 0.22}px)` }}>
          <path fill="#3f5161" d="M0,440 L160,380 L340,420 L520,340 L700,400 L880,320 L1060,380 L1240,340 L1440,400 L1440,500 L0,500 Z" />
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
              Los páramos nos <span className="text-paramo-600">escuchan</span>.<br />
              Aprendamos a <span className="relative inline-block"><span className="relative z-10">leerlos</span><span className="absolute inset-x-0 bottom-1 h-3 bg-amber-300/60 -z-0 rounded-sm" /></span>.
            </h1>

            <p className="mt-6 text-base sm:text-lg text-mist-700 max-w-xl text-balance">
              Una escuela viva para comunidades que cuidan el agua. Formación, monitoreo participativo y datos en tiempo real para proteger nuestros páramos colombianos.
            </p>

            <div className="mt-8 flex flex-col sm:flex-row gap-3">
              <a href="#nosotros" className="group inline-flex items-center justify-center gap-2 px-6 py-3.5 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl shadow-lg shadow-paramo-700/30 transition-all hover:-translate-y-0.5 hover:shadow-xl">
                Empezar a aprender
                <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
              </a>
              <Link href="/sensores" className="inline-flex items-center justify-center gap-2 px-6 py-3.5 bg-white/80 backdrop-blur hover:bg-white text-paramo-800 font-semibold rounded-xl border border-paramo-200 transition-all">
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
                  <p className="text-xs text-mist-500 uppercase tracking-wider">Sensor · Páramo de Santurbán</p>
                  <h3 className="text-lg font-bold text-paramo-900 mt-1">Estación El Roble</h3>
                </div>
                <div className="w-10 h-10 rounded-xl bg-paramo-100 flex items-center justify-center">
                  <Activity className="w-5 h-5 text-paramo-600" />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-3">
                <div className="p-3 rounded-xl bg-gradient-to-br from-blue-50 to-blue-100/50 border border-blue-200/50">
                  <Thermometer className="w-4 h-4 text-blue-600 mb-2" />
                  <p className="text-xs text-mist-600">Temperatura</p>
                  <p className={cn("text-xl font-bold text-blue-700 tabular-nums transition-transform duration-500", tick && "scale-110")}>{sensor.temp}°C</p>
                </div>
                <div className="p-3 rounded-xl bg-gradient-to-br from-cyan-50 to-cyan-100/50 border border-cyan-200/50">
                  <Droplets className="w-4 h-4 text-cyan-600 mb-2" />
                  <p className="text-xs text-mist-600">Humedad</p>
                  <p className={cn("text-xl font-bold text-cyan-700 tabular-nums transition-transform duration-500", tick && "scale-110")}>{sensor.hum}%</p>
                </div>
                <div className="p-3 rounded-xl bg-gradient-to-br from-emerald-50 to-emerald-100/50 border border-emerald-200/50">
                  <Activity className="w-4 h-4 text-emerald-600 mb-2" />
                  <p className="text-xs text-mist-600">pH agua</p>
                  <p className={cn("text-xl font-bold text-emerald-700 tabular-nums transition-transform duration-500", tick && "scale-110")}>{sensor.ph}</p>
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
'''

# 2. Arreglar la Navbar del inicio
FILES["components/Navbar.tsx"] = r'''"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Mountain, Menu, X, User } from "lucide-react";
import { cn } from "@/lib/utils";

const NAV_LINKS = [
  { href: "/aula", label: "Aula" },
  { href: "/sensores", label: "Monitoreo" },
  { href: "/comunidad", label: "Comunidad" },
  { href: "#nosotros", label: "Nosotros" },
];

export function Navbar({ user }: { user?: { email: string; fullName?: string | null } | null }) {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 20);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header className={cn("fixed top-0 inset-x-0 z-50 transition-all duration-300", scrolled ? "bg-white/80 backdrop-blur-lg shadow-sm border-b border-mist-200/60" : "bg-transparent")}>
      <nav className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 lg:h-20">
          <Link href="/" className="flex items-center gap-2 group">
            <span className="inline-flex items-center justify-center w-10 h-10 rounded-xl bg-gradient-to-br from-paramo-500 to-paramo-700 text-white shadow-lg shadow-paramo-600/20 group-hover:scale-105 transition-transform">
              <Mountain className="w-5 h-5" />
            </span>
            <div className="flex flex-col leading-tight">
              <span className="font-bold text-paramo-900 text-sm sm:text-base">Escuela Viva</span>
              <span className="text-[10px] sm:text-xs text-mist-500 tracking-wide uppercase">de Paramos</span>
            </div>
          </Link>

          <div className="hidden md:flex items-center gap-1">
            {NAV_LINKS.map((link) => (
              <Link key={link.href} href={link.href} className="px-4 py-2 text-sm font-medium text-mist-700 hover:text-paramo-700 rounded-lg hover:bg-paramo-50 transition-colors">
                {link.label}
              </Link>
            ))}
            {user ? (
              <Link href="/aula" className="ml-2 inline-flex items-center gap-2 px-5 py-2.5 text-sm font-semibold text-white bg-paramo-700 hover:bg-paramo-800 rounded-lg shadow-md shadow-paramo-700/20 transition-all hover:shadow-lg hover:-translate-y-0.5">
                <User className="w-4 h-4" /> Ir al Aula
              </Link>
            ) : (
              <Link href="/login" className="ml-2 px-5 py-2.5 text-sm font-semibold text-white bg-paramo-700 hover:bg-paramo-800 rounded-lg shadow-md shadow-paramo-700/20 transition-all hover:shadow-lg hover:-translate-y-0.5">
                Ingresar
              </Link>
            )}
          </div>

          <button onClick={() => setOpen(!open)} className="md:hidden p-2 rounded-lg text-mist-700 hover:bg-mist-100" aria-label="Menu">
            {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {open && (
          <div className="md:hidden pb-4 space-y-1">
            {NAV_LINKS.map((link) => (
              <Link key={link.href} href={link.href} onClick={() => setOpen(false)} className="block px-4 py-2.5 text-sm font-medium text-mist-700 rounded-lg hover:bg-paramo-50">
                {link.label}
              </Link>
            ))}
            <Link href={user ? "/aula" : "/login"} className="block px-4 py-2.5 mt-2 text-center text-sm font-semibold text-white bg-paramo-700 rounded-lg">
              {user ? "Ir al Aula" : "Ingresar"}
            </Link>
          </div>
        )}
      </nav>
    </header>
  );
}
'''

# 3. Pilares con los enlaces correctos
FILES["components/Pillars.tsx"] = r'''import Link from "next/link";
import { BookOpen, Activity, Users, ArrowUpRight } from "lucide-react";

const PILLARS = [
  {
    icon: BookOpen,
    title: "Aula Viva",
    description: "Rutas de aprendizaje sobre ecología, hidrología y legislación del páramo. Aprende a tu ritmo y certifícate como monitor comunitario.",
    iconClass: "bg-paramo-100 text-paramo-700 group-hover:bg-paramo-600 group-hover:text-white",
    cardClass: "hover:border-paramo-400",
    href: "/aula",
  },
  {
    icon: Activity,
    title: "Monitoreo Participativo",
    description: "Registra observaciones en campo, consulta datos de sensores en tiempo real y visualiza el estado del ecosistema en mapas interactivos.",
    iconClass: "bg-cyan-100 text-cyan-700 group-hover:bg-cyan-600 group-hover:text-white",
    cardClass: "hover:border-cyan-400",
    href: "/sensores",
  },
  {
    icon: Users,
    title: "Comunidad",
    description: "Conecta con otros monitores, comparte saberes locales y coordina acciones de conservación con tu vereda y organizaciones aliadas.",
    iconClass: "bg-amber-100 text-amber-700 group-hover:bg-amber-500 group-hover:text-white",
    cardClass: "hover:border-amber-400",
    href: "/comunidad",
  },
];

export function Pillars() {
  return (
    <section id="nosotros" className="relative py-20 sm:py-28 bg-mist-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="max-w-3xl mx-auto text-center mb-14">
          <p className="text-xs sm:text-sm font-semibold uppercase tracking-wider text-paramo-600 mb-3">Tres pilares</p>
          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-paramo-900 text-balance">Una escuela, un territorio, una comunidad</h2>
          <p className="mt-4 text-mist-600 text-base sm:text-lg text-balance">Formación, datos y organización se entrelazan para que cada monitor pueda cuidar el páramo con conocimiento y evidencia.</p>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          {PILLARS.map((pillar) => {
            const Icon = pillar.icon;
            return (
              <Link key={pillar.title} href={pillar.href} className={`group relative bg-white rounded-2xl p-6 sm:p-8 border border-mist-200 ${pillar.cardClass} transition-all duration-300 hover:shadow-xl hover:-translate-y-1 block`}>
                <div className={`w-12 h-12 rounded-xl flex items-center justify-center mb-5 transition-all duration-300 ${pillar.iconClass}`}>
                  <Icon className="w-6 h-6" />
                </div>
                <h3 className="text-xl font-bold text-paramo-900 mb-3">{pillar.title}</h3>
                <p className="text-mist-600 leading-relaxed text-sm sm:text-base">{pillar.description}</p>
                <div className="mt-6 inline-flex items-center gap-1.5 text-sm font-semibold text-paramo-700 group-hover:gap-2.5 transition-all">
                  Explorar <ArrowUpRight className="w-4 h-4" />
                </div>
              </Link>
            );
          })}
        </div>
      </div>
    </section>
  );
}
'''

# 4. AppNavbar (para que soporte que el usuario sea opcional)
FILES["components/AppNavbar.tsx"] = r'''"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Mountain, LogOut, Menu, X, User as UserIcon, MapPin } from "lucide-react";
import { logoutAction } from "@/app/(auth)/actions";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/aula", label: "Aula" },
  { href: "/cuaderno", label: "Cuaderno" },
  { href: "/sensores", label: "Sensores" },
  { href: "/comunidad", label: "Comunidad" },
];

export function AppNavbar({ user }: { user?: { email: string; fullName?: string | null; region?: string | null } | null }) {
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
            <span className="font-bold text-paramo-900 text-sm hidden sm:inline">Escuela Viva</span>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {LINKS.map((link) => {
              const active = pathname.startsWith(link.href);
              return (
                <Link key={link.href} href={link.href} className={cn("px-3 py-2 text-sm font-medium rounded-lg transition-colors", active ? "bg-paramo-50 text-paramo-800" : "text-mist-700 hover:text-paramo-700 hover:bg-mist-100")}>
                  {link.label}
                </Link>
              );
            })}
          </nav>

          <div className="flex items-center gap-2">
            {user ? (
              <div className="relative">
                <button onClick={() => setMenuOpen(!menuOpen)} className="flex items-center gap-2 px-2 py-1.5 rounded-lg hover:bg-mist-100 transition">
                  <span className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-paramo-100 text-paramo-700 text-sm font-bold">
                    {user.fullName?.[0]?.toUpperCase() || user.email[0].toUpperCase()}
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
                      <button onClick={() => logoutAction()} className="w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 flex items-center gap-2 transition">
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

            <button onClick={() => setOpen(!open)} className="md:hidden p-2 rounded-lg text-mist-700 hover:bg-mist-100" aria-label="Menu">
              {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {open && (
          <nav className="md:hidden pb-3 space-y-1">
            {LINKS.map((link) => (
              <Link key={link.href} href={link.href} onClick={() => setOpen(false)} className={cn("block px-3 py-2 text-sm font-medium rounded-lg", pathname.startsWith(link.href) ? "bg-paramo-50 text-paramo-800" : "text-mist-700 hover:bg-mist-100")}>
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

# 5. Comunidad (Lectura pública, escritura privada)
FILES["app/comunidad/page.tsx"] = r'''import Link from "next/link";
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
'''

# 6. Detalle del post (Lectura pública, comentario privado)
FILES["app/comunidad/[id]/page.tsx"] = r'''import { notFound } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, MessageSquare, User, LogIn } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { CommentForm } from "@/components/CommentForm";

export default async function PostDetailPage({ params }: { params: { id: string } }) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();

  let profile = null;
  if (user) {
    const { data } = await supabase.from("profiles").select("full_name, region").eq("id", user.id).single();
    profile = data;
  }

  const [{ data: post }, { data: comments }] = await Promise.all([
    supabase.from("posts").select("*, profiles(full_name)").eq("id", params.id).single(),
    supabase.from("comments").select("*, profiles(full_name)").eq("post_id", params.id).order("created_at", { ascending: true }),
  ]);

  if (!post) notFound();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={user ? { email: user.email!, fullName: profile?.full_name, region: profile?.region } : null} />
      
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
          <div className="mt-6 text-mist-700 leading-relaxed whitespace-pre-line">{post.content}</div>
        </article>

        <div className="mt-8">
          <h2 className="text-lg font-bold text-paramo-900 mb-4 flex items-center gap-2">
            <MessageSquare className="w-5 h-5 text-paramo-600" /> Respuestas ({(comments || []).length})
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
            {user ? (
              <CommentForm postId={post.id} />
            ) : (
              <div className="text-center py-4">
                <p className="text-sm text-mist-600 mb-3">Inicia sesión para responder a esta publicación.</p>
                <Link href="/login" className="inline-flex items-center gap-2 px-5 py-2 bg-paramo-700 text-white rounded-lg font-semibold hover:bg-paramo-800 transition">
                  <LogIn className="w-4 h-4" /> Iniciar Sesión
                </Link>
              </div>
            )}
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

print("\nListo. Navegacion y permisos publicos/privados actualizados.")
