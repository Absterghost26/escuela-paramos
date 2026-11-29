"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Mountain, LogOut, Menu, X, User as UserIcon, MapPin, UserCircle, ShieldAlert } from "lucide-react";
import { logoutAction } from "@/app/(auth)/actions";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/aula", label: "Aula" },
  { href: "/cuaderno", label: "Cuaderno" },
  { href: "/sensores", label: "Sensores" },
  { href: "/comunidad", label: "Comunidad" },
];

export function AppNavbar({ user }: { user?: { email: string; fullName?: string | null; region?: string | null; role?: string } | null }) {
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
            <span className="font-bold text-paramo-900 text-sm hidden sm:inline">Escuela Popular</span>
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
                      
                      {user.role === 'admin' && (
                        <Link href="/admin/denuncias" onClick={() => setMenuOpen(false)} className="w-full text-left px-3 py-2 text-sm text-red-600 font-bold hover:bg-red-50 flex items-center gap-2 transition">
                          <ShieldAlert className="w-4 h-4" /> Moderación
                        </Link>
                      )}
                      <Link href="/perfil" onClick={() => setMenuOpen(false)} className="w-full text-left px-3 py-2 text-sm text-mist-700 hover:bg-mist-50 flex items-center gap-2 transition">
                        <UserCircle className="w-4 h-4" /> Mi Perfil
                      </Link>
                      <button onClick={() => logoutAction()} className="w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 flex items-center gap-2 transition border-t border-mist-100 mt-1">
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
