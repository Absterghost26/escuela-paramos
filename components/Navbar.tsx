"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Mountain, Menu, X, User } from "lucide-react";
import { cn } from "@/lib/utils";

const NAV_LINKS = [
  { href: "#aula", label: "Aula" },
  { href: "#monitoreo", label: "Monitoreo" },
  { href: "#comunidad", label: "Comunidad" },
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
    <header
      className={cn(
        "fixed top-0 inset-x-0 z-50 transition-all duration-300",
        scrolled
          ? "bg-white/80 backdrop-blur-lg shadow-sm border-b border-mist-200/60"
          : "bg-transparent"
      )}
    >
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
              <Link
                key={link.href}
                href={link.href}
                className="px-4 py-2 text-sm font-medium text-mist-700 hover:text-paramo-700 rounded-lg hover:bg-paramo-50 transition-colors"
              >
                {link.label}
              </Link>
            ))}
            {user ? (
              <Link
                href="/aula"
                className="ml-2 inline-flex items-center gap-2 px-5 py-2.5 text-sm font-semibold text-white bg-paramo-700 hover:bg-paramo-800 rounded-lg shadow-md shadow-paramo-700/20 transition-all hover:shadow-lg hover:-translate-y-0.5"
              >
                <User className="w-4 h-4" />
                Ir al Aula
              </Link>
            ) : (
              <Link
                href="/login"
                className="ml-2 px-5 py-2.5 text-sm font-semibold text-white bg-paramo-700 hover:bg-paramo-800 rounded-lg shadow-md shadow-paramo-700/20 transition-all hover:shadow-lg hover:-translate-y-0.5"
              >
                Ingresar
              </Link>
            )}
          </div>

          <button
            onClick={() => setOpen(!open)}
            className="md:hidden p-2 rounded-lg text-mist-700 hover:bg-mist-100"
            aria-label="Menu"
          >
            {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {open && (
          <div className="md:hidden pb-4 space-y-1">
            {NAV_LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setOpen(false)}
                className="block px-4 py-2.5 text-sm font-medium text-mist-700 rounded-lg hover:bg-paramo-50"
              >
                {link.label}
              </Link>
            ))}
            <Link
              href={user ? "/aula" : "/login"}
              className="block px-4 py-2.5 mt-2 text-center text-sm font-semibold text-white bg-paramo-700 rounded-lg"
            >
              {user ? "Ir al Aula" : "Ingresar"}
            </Link>
          </div>
        )}
      </nav>
    </header>
  );
}
