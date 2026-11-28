import os

FILES = {}

FILES["lib/supabase/server.ts"] = r'''import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

export function createClient() {
  const cookieStore = cookies();

  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    {
      cookies: {
        getAll() {
          return cookieStore.getAll();
        },
        setAll(cookiesToSet) {
          try {
            cookiesToSet.forEach(({ name, value, options }) =>
              cookieStore.set(name, value, options)
            );
          } catch {
            // Called from Server Component - ignore
          }
        },
      },
    }
  );
}
'''

FILES["middleware.ts"] = r'''import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";

const PROTECTED = ["/aula", "/perfil", "/cuaderno", "/sensores"];

export async function middleware(request: NextRequest) {
  let response = NextResponse.next({ request });

  const supabase = createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
    {
      cookies: {
        getAll() {
          return request.cookies.getAll();
        },
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value }) =>
            request.cookies.set(name, value)
          );
          response = NextResponse.next({ request });
          cookiesToSet.forEach(({ name, value, options }) =>
            response.cookies.set(name, value, options)
          );
        },
      },
    }
  );

  const {
    data: { user },
  } = await supabase.auth.getUser();

  const path = request.nextUrl.pathname;
  const isProtected = PROTECTED.some((p) => path.startsWith(p));

  if (!user && isProtected) {
    const url = request.nextUrl.clone();
    url.pathname = "/login";
    url.searchParams.set("redirectTo", path);
    return NextResponse.redirect(url);
  }

  if (user && (path === "/login" || path === "/register")) {
    const url = request.nextUrl.clone();
    url.pathname = "/aula";
    return NextResponse.redirect(url);
  }

  return response;
}

export const config = {
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|.*\\.(?:svg|png|jpg|jpeg|gif|webp)$).*)",
  ],
};
'''

FILES["app/(auth)/actions.ts"] = r'''"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export type AuthState = { error: string | null };

export async function loginAction(
  _prev: AuthState,
  formData: FormData
): Promise<AuthState> {
  const supabase = createClient();
  const email = String(formData.get("email") || "");
  const password = String(formData.get("password") || "");

  const { error } = await supabase.auth.signInWithPassword({ email, password });
  if (error) return { error: error.message };

  const redirectTo = String(formData.get("redirectTo") || "/aula");
  revalidatePath("/", "layout");
  redirect(redirectTo);
}

export async function registerAction(
  _prev: AuthState,
  formData: FormData
): Promise<AuthState> {
  const supabase = createClient();
  const email = String(formData.get("email") || "");
  const password = String(formData.get("password") || "");
  const fullName = String(formData.get("fullName") || "");
  const region = String(formData.get("region") || "");

  if (password.length < 6) {
    return { error: "La contrasena debe tener al menos 6 caracteres." };
  }

  const { error } = await supabase.auth.signUp({
    email,
    password,
    options: { data: { full_name: fullName, region } },
  });
  if (error) return { error: error.message };

  revalidatePath("/", "layout");
  redirect("/aula");
}

export async function logoutAction() {
  const supabase = createClient();
  await supabase.auth.signOut();
  revalidatePath("/", "layout");
  redirect("/login");
}
'''

FILES["components/AuthForm.tsx"] = r'''"use client";

import { useFormState, useFormStatus } from "react-dom";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { AlertCircle, Loader2, Mail, Lock, User, MapPin } from "lucide-react";
import { loginAction, registerAction, type AuthState } from "@/app/(auth)/actions";

function SubmitButton({ label }: { label: string }) {
  const { pending } = useFormStatus();
  return (
    <button
      type="submit"
      disabled={pending}
      className="w-full inline-flex items-center justify-center gap-2 px-6 py-3.5 bg-paramo-700 hover:bg-paramo-800 disabled:opacity-60 text-white font-semibold rounded-xl shadow-lg shadow-paramo-700/20 transition-all hover:-translate-y-0.5"
    >
      {pending ? (
        <>
          <Loader2 className="w-4 h-4 animate-spin" /> Procesando...
        </>
      ) : (
        label
      )}
    </button>
  );
}

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const isLogin = mode === "login";
  const searchParams = useSearchParams();
  const redirectTo = searchParams.get("redirectTo") || "/aula";

  const action = isLogin ? loginAction : registerAction;
  const initialState: AuthState = { error: null };
  const [state, formAction] = useFormState(action, initialState);

  return (
    <form action={formAction} className="space-y-4">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
          <span>{state.error}</span>
        </div>
      )}

      {isLogin && <input type="hidden" name="redirectTo" value={redirectTo} />}

      {!isLogin && (
        <>
          <div>
            <label htmlFor="fullName" className="block text-sm font-medium text-mist-700 mb-1.5">
              Nombre completo
            </label>
            <div className="relative">
              <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
              <input
                id="fullName"
                name="fullName"
                type="text"
                required
                placeholder="Maria Chindoy"
                className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-paramo-500 focus:border-transparent"
              />
            </div>
          </div>

          <div>
            <label htmlFor="region" className="block text-sm font-medium text-mist-700 mb-1.5">
              Vereda / municipio
            </label>
            <div className="relative">
              <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
              <input
                id="region"
                name="region"
                type="text"
                required
                placeholder="Paramo de Santurban"
                className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-paramo-500 focus:border-transparent"
              />
            </div>
          </div>
        </>
      )}

      <div>
        <label htmlFor="email" className="block text-sm font-medium text-mist-700 mb-1.5">
          Correo electronico
        </label>
        <div className="relative">
          <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
          <input
            id="email"
            name="email"
            type="email"
            required
            autoComplete="email"
            placeholder="tu@correo.com"
            className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-paramo-500 focus:border-transparent"
          />
        </div>
      </div>

      <div>
        <label htmlFor="password" className="block text-sm font-medium text-mist-700 mb-1.5">
          Contrasena
        </label>
        <div className="relative">
          <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
          <input
            id="password"
            name="password"
            type="password"
            required
            minLength={6}
            autoComplete={isLogin ? "current-password" : "new-password"}
            placeholder="********"
            className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-paramo-500 focus:border-transparent"
          />
        </div>
      </div>

      <div className="pt-2">
        <SubmitButton label={isLogin ? "Ingresar" : "Crear cuenta"} />
      </div>

      <p className="text-center text-sm text-mist-600 pt-2">
        {isLogin ? "Aun no tienes cuenta? " : "Ya tienes cuenta? "}
        <Link
          href={isLogin ? "/register" : "/login"}
          className="font-semibold text-paramo-700 hover:text-paramo-900 hover:underline"
        >
          {isLogin ? "Registrate" : "Ingresa"}
        </Link>
      </p>
    </form>
  );
}
'''

FILES["app/(auth)/layout.tsx"] = r'''import Link from "next/link";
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
            <span className="font-bold text-sm">Escuela Viva</span>
            <span className="text-[10px] text-mist-300 uppercase tracking-wide">
              de Paramos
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
          Escuela Viva de Paramos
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
'''

FILES["app/(auth)/login/page.tsx"] = r'''import { Suspense } from "react";
import { AuthForm } from "@/components/AuthForm";

export const metadata = { title: "Ingresar - Escuela Viva de Paramos" };

export default function LoginPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-paramo-900">Bienvenido de vuelta</h1>
      <p className="mt-2 mb-8 text-mist-600">
        Ingresa para continuar tu formacion como monitor comunitario.
      </p>
      <Suspense fallback={<div className="h-96" />}>
        <AuthForm mode="login" />
      </Suspense>
    </div>
  );
}
'''

FILES["app/(auth)/register/page.tsx"] = r'''import { Suspense } from "react";
import { AuthForm } from "@/components/AuthForm";

export const metadata = { title: "Registro - Escuela Viva de Paramos" };

export default function RegisterPage() {
  return (
    <div>
      <h1 className="text-3xl font-bold text-paramo-900">Unete a la escuela</h1>
      <p className="mt-2 mb-8 text-mist-600">
        Crea tu cuenta para aprender, monitorear y proteger el paramo.
      </p>
      <Suspense fallback={<div className="h-96" />}>
        <AuthForm mode="register" />
      </Suspense>
    </div>
  );
}
'''

FILES["components/AppNavbar.tsx"] = r'''"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Mountain, BookOpen, MapPin, LogOut, Menu, X } from "lucide-react";
import { logoutAction } from "@/app/(auth)/actions";
import { cn } from "@/lib/utils";

const LINKS = [
  { href: "/aula", label: "Aula" },
  { href: "/cuaderno", label: "Cuaderno" },
  { href: "/sensores", label: "Sensores" },
];

export function AppNavbar({
  user,
}: {
  user: { email: string; fullName?: string | null; region?: string | null };
}) {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className="sticky top-0 inset-x-0 z-40 bg-white/85 backdrop-blur-lg border-b border-mist-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link href="/aula" className="flex items-center gap-2 group">
            <span className="inline-flex items-center justify-center w-9 h-9 rounded-lg bg-gradient-to-br from-paramo-500 to-paramo-700 text-white shadow-md shadow-paramo-600/20 group-hover:scale-105 transition-transform">
              <Mountain className="w-4 h-4" />
            </span>
            <span className="font-bold text-paramo-900 text-sm hidden sm:inline">
              Escuela Viva
            </span>
          </Link>

          <nav className="hidden md:flex items-center gap-1">
            {LINKS.map((link) => {
              const active = pathname.startsWith(link.href);
              return (
                <Link
                  key={link.href}
                  href={link.href}
                  className={cn(
                    "px-3 py-2 text-sm font-medium rounded-lg transition-colors",
                    active
                      ? "bg-paramo-50 text-paramo-800"
                      : "text-mist-700 hover:text-paramo-700 hover:bg-mist-100"
                  )}
                >
                  {link.label}
                </Link>
              );
            })}
          </nav>

          <div className="flex items-center gap-2">
            <div className="relative">
              <button
                onClick={() => setMenuOpen(!menuOpen)}
                className="flex items-center gap-2 px-2 py-1.5 rounded-lg hover:bg-mist-100 transition"
              >
                <span className="inline-flex items-center justify-center w-8 h-8 rounded-full bg-paramo-100 text-paramo-700 text-sm font-bold">
                  {user.fullName?.[0]?.toUpperCase() || user.email[0].toUpperCase()}
                </span>
                <span className="hidden sm:block text-sm font-medium text-mist-800 max-w-[140px] truncate">
                  {user.fullName || user.email}
                </span>
              </button>

              {menuOpen && (
                <>
                  <div
                    className="fixed inset-0 z-10"
                    onClick={() => setMenuOpen(false)}
                  />
                  <div className="absolute right-0 mt-1 w-56 bg-white rounded-xl shadow-xl border border-mist-200 py-1.5 z-20">
                    <div className="px-3 py-2 border-b border-mist-100">
                      <p className="text-sm font-semibold text-paramo-900 truncate">
                        {user.fullName || "Monitor"}
                      </p>
                      <p className="text-xs text-mist-500 truncate">{user.email}</p>
                    </div>
                    {user.region && (
                      <div className="px-3 py-2 border-b border-mist-100">
                        <p className="text-xs text-mist-500">Region</p>
                        <p className="text-sm text-paramo-700 flex items-center gap-1">
                          <MapPin className="w-3 h-3" /> {user.region}
                        </p>
                      </div>
                    )}
                    <button
                      onClick={() => logoutAction()}
                      className="w-full text-left px-3 py-2 text-sm text-red-600 hover:bg-red-50 flex items-center gap-2 transition"
                    >
                      <LogOut className="w-4 h-4" /> Cerrar sesion
                    </button>
                  </div>
                </>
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
        </div>

        {open && (
          <nav className="md:hidden pb-3 space-y-1">
            {LINKS.map((link) => (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setOpen(false)}
                className={cn(
                  "block px-3 py-2 text-sm font-medium rounded-lg",
                  pathname.startsWith(link.href)
                    ? "bg-paramo-50 text-paramo-800"
                    : "text-mist-700 hover:bg-mist-100"
                )}
              >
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

FILES["components/CourseCard.tsx"] = r'''import Link from "next/link";
import {
  BookOpen, Droplets, Bird, Activity, Scale, Clock, ArrowRight,
} from "lucide-react";

const ICONS: Record<string, typeof BookOpen> = {
  BookOpen, Droplets, Bird, Activity, Scale,
};

const COLORS: Record<string, { bg: string; text: string; ring: string; bar: string; hover: string }> = {
  paramo: { bg: "bg-paramo-100", text: "text-paramo-700", ring: "ring-paramo-200", bar: "bg-paramo-600", hover: "hover:border-paramo-400 hover:shadow-paramo-900/10" },
  cyan: { bg: "bg-cyan-100", text: "text-cyan-700", ring: "ring-cyan-200", bar: "bg-cyan-600", hover: "hover:border-cyan-400 hover:shadow-cyan-900/10" },
  amber: { bg: "bg-amber-100", text: "text-amber-700", ring: "ring-amber-200", bar: "bg-amber-500", hover: "hover:border-amber-400 hover:shadow-amber-900/10" },
  emerald: { bg: "bg-emerald-100", text: "text-emerald-700", ring: "ring-emerald-200", bar: "bg-emerald-600", hover: "hover:border-emerald-400 hover:shadow-emerald-900/10" },
};

export type CourseWithProgress = {
  id: string;
  slug: string;
  title: string;
  description: string | null;
  icon: string | null;
  level: string | null;
  duration_minutes: number | null;
  color: string | null;
  totalLessons: number;
  completedLessons: number;
};

export function CourseCard({ course }: { course: CourseWithProgress }) {
  const Icon = ICONS[course.icon || "BookOpen"] || BookOpen;
  const color = COLORS[course.color || "paramo"] || COLORS.paramo;
  const pct = course.totalLessons > 0
    ? Math.round((course.completedLessons / course.totalLessons) * 100)
    : 0;
  const done = pct === 100 && course.totalLessons > 0;

  return (
    <Link
      href={`/aula/${course.slug}`}
      className={`group block bg-white rounded-2xl p-6 border border-mist-200 transition-all duration-300 hover:shadow-xl hover:-translate-y-1 ${color.hover}`}
    >
      <div className="flex items-start justify-between mb-4">
        <div className={`w-12 h-12 rounded-xl ${color.bg} ${color.text} flex items-center justify-center group-hover:scale-105 transition`}>
          <Icon className="w-6 h-6" />
        </div>
        <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-1 rounded-full bg-mist-100 text-mist-600">
          {course.level}
        </span>
      </div>

      <h3 className="text-lg font-bold text-paramo-900 leading-snug text-balance">
        {course.title}
      </h3>
      <p className="mt-2 text-sm text-mist-600 line-clamp-3">
        {course.description}
      </p>

      <div className="mt-5 flex items-center gap-3 text-xs text-mist-500">
        <span className="flex items-center gap-1">
          <BookOpen className="w-3.5 h-3.5" />
          {course.totalLessons} lecciones
        </span>
        <span className="flex items-center gap-1">
          <Clock className="w-3.5 h-3.5" />
          {course.duration_minutes} min
        </span>
      </div>

      <div className="mt-4">
        <div className="flex items-center justify-between text-xs mb-1.5">
          <span className="text-mist-500">
            {course.completedLessons}/{course.totalLessons} completadas
          </span>
          <span className={`font-semibold ${color.text}`}>{pct}%</span>
        </div>
        <div className="h-1.5 bg-mist-100 rounded-full overflow-hidden">
          <div
            className={`h-full ${color.bar} rounded-full transition-all duration-700 ease-out`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>

      <div className={`mt-5 inline-flex items-center gap-1.5 text-sm font-semibold ${color.text} group-hover:gap-2.5 transition-all`}>
        {done ? "Repasar curso" : course.completedLessons > 0 ? "Continuar" : "Empezar"}
        <ArrowRight className="w-4 h-4" />
      </div>
    </Link>
  );
}
'''

FILES["app/aula/page.tsx"] = r'''import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { CourseCard, type CourseWithProgress } from "@/components/CourseCard";

export const metadata = { title: "Aula Viva - Escuela de Paramos" };

export default async function AulaPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: courses }, { data: lessons }, { data: progress }] =
    await Promise.all([
      supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
      supabase.from("courses").select("*").order("created_at"),
      supabase.from("lessons").select("id, course_id"),
      supabase.from("lesson_progress").select("lesson_id").eq("user_id", user.id),
    ]);

  const completedIds = new Set((progress || []).map((p) => p.lesson_id));

  const coursesWithProgress: CourseWithProgress[] = (courses || []).map((c) => {
    const courseLessons = (lessons || []).filter((l) => l.course_id === c.id);
    const completed = courseLessons.filter((l) => completedIds.has(l.id)).length;
    return { ...c, totalLessons: courseLessons.length, completedLessons: completed };
  });

  const totalLessons = coursesWithProgress.reduce((s, c) => s + c.totalLessons, 0);
  const totalDone = coursesWithProgress.reduce((s, c) => s + c.completedLessons, 0);
  const globalPct = totalLessons > 0 ? Math.round((totalDone / totalLessons) * 100) : 0;

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar
        user={{
          email: user.email!,
          fullName: profile?.full_name,
          region: profile?.region,
        }}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-14">
        <div className="grid lg:grid-cols-3 gap-6 mb-10">
          <div className="lg:col-span-2">
            <h1 className="text-3xl sm:text-4xl font-bold text-paramo-900 text-balance">
              Aula Viva
            </h1>
            <p className="mt-2 text-mist-600 max-w-2xl">
              Hola{profile?.full_name ? `, ${profile.full_name.split(" ")[0]}` : ""}. Continua tu formacion como monitor comunitario del paramo.
            </p>
          </div>

          <div className="bg-gradient-to-br from-paramo-700 to-paramo-900 rounded-2xl p-6 text-white shadow-lg shadow-paramo-900/20">
            <p className="text-xs uppercase tracking-wider text-paramo-200">
              Tu progreso global
            </p>
            <div className="mt-2 flex items-end gap-2">
              <span className="text-4xl font-bold">{globalPct}%</span>
              <span className="text-sm text-paramo-200 mb-1.5">
                {totalDone}/{totalLessons} lecciones
              </span>
            </div>
            <div className="mt-4 h-2 bg-white/15 rounded-full overflow-hidden">
              <div
                className="h-full bg-amber-400 rounded-full transition-all duration-700"
                style={{ width: `${globalPct}%` }}
              />
            </div>
            <p className="mt-3 text-xs text-paramo-100/70">
              {globalPct === 100
                ? "Felicitaciones! Completaste todas las rutas."
                : globalPct > 0
                ? "Buen avance! Sigue asi."
                : "Empieza por cualquier curso para arrancar."}
            </p>
          </div>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
          {coursesWithProgress.map((course) => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      </main>
    </div>
  );
}
'''

FILES["app/aula/[slug]/page.tsx"] = r'''import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { ArrowLeft, CheckCircle2, Clock, BookOpen, PlayCircle } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";

export default async function CoursePage({
  params,
}: {
  params: { slug: string };
}) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: course }] = await Promise.all([
    supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
    supabase.from("courses").select("*").eq("slug", params.slug).single(),
  ]);

  if (!course) notFound();

  const { data: lessons } = await supabase
    .from("lessons")
    .select("id, slug, title, order_index, duration_minutes")
    .eq("course_id", course.id)
    .order("order_index");

  const { data: progress } = await supabase
    .from("lesson_progress")
    .select("lesson_id")
    .eq("user_id", user.id)
    .in("lesson_id", (lessons || []).map((l) => l.id));

  const completedIds = new Set((progress || []).map((p) => p.lesson_id));
  const completed = (lessons || []).filter((l) => completedIds.has(l.id)).length;
  const total = lessons?.length || 0;
  const pct = total > 0 ? Math.round((completed / total) * 100) : 0;

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar
        user={{
          email: user.email!,
          fullName: profile?.full_name,
          region: profile?.region,
        }}
      />

      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link
          href="/aula"
          className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6 transition"
        >
          <ArrowLeft className="w-4 h-4" /> Volver al Aula
        </Link>

        <div className="bg-white rounded-2xl p-6 sm:p-8 border border-mist-200 shadow-sm">
          <span className="inline-block text-[10px] font-semibold uppercase tracking-wider px-2.5 py-1 rounded-full bg-paramo-100 text-paramo-700">
            {course.level}
          </span>
          <h1 className="mt-3 text-3xl sm:text-4xl font-bold text-paramo-900 text-balance">
            {course.title}
          </h1>
          <p className="mt-3 text-mist-600 leading-relaxed max-w-3xl">
            {course.description}
          </p>

          <div className="mt-6 flex items-center gap-5 text-sm text-mist-600 flex-wrap">
            <span className="flex items-center gap-1.5">
              <BookOpen className="w-4 h-4" /> {total} lecciones
            </span>
            <span className="flex items-center gap-1.5">
              <Clock className="w-4 h-4" /> {course.duration_minutes} min
            </span>
            <span className="flex items-center gap-1.5 font-semibold text-paramo-700">
              {completed}/{total} completadas - {pct}%
            </span>
          </div>

          <div className="mt-4 h-2 bg-mist-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-paramo-600 rounded-full transition-all duration-700"
              style={{ width: `${pct}%` }}
            />
          </div>
        </div>

        <h2 className="mt-10 mb-4 text-lg font-bold text-paramo-900">
          Lecciones del curso
        </h2>

        <ol className="space-y-3">
          {(lessons || []).map((lesson, i) => {
            const isDone = completedIds.has(lesson.id);
            return (
              <li key={lesson.id}>
                <Link
                  href={`/aula/${course.slug}/lessons/${lesson.slug}`}
                  className="group flex items-center gap-4 p-4 bg-white rounded-xl border border-mist-200 hover:border-paramo-400 hover:shadow-md transition-all"
                >
                  <div className="shrink-0 w-10 h-10 rounded-full flex items-center justify-center bg-mist-100 text-mist-500 group-hover:bg-paramo-100 group-hover:text-paramo-700 transition">
                    {isDone ? (
                      <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                    ) : (
                      <span className="font-bold text-sm">{i + 1}</span>
                    )}
                  </div>

                  <div className="flex-1 min-w-0">
                    <h3 className={`font-semibold truncate ${isDone ? "text-mist-500" : "text-paramo-900"}`}>
                      {lesson.title}
                    </h3>
                    <p className="text-xs text-mist-500 mt-0.5 flex items-center gap-1">
                      <Clock className="w-3 h-3" /> {lesson.duration_minutes} min
                      {isDone && <span className="ml-2 text-emerald-600 font-medium">- Completada</span>}
                    </p>
                  </div>

                  <PlayCircle className="w-6 h-6 text-mist-300 group-hover:text-paramo-600 transition shrink-0" />
                </Link>
              </li>
            );
          })}
        </ol>
      </main>
    </div>
  );
}
'''

FILES["app/aula/actions.ts"] = r'''"use server";

import { revalidatePath } from "next/cache";
import { createClient } from "@/lib/supabase/server";

export async function toggleLesson(lessonId: string, courseSlug: string, complete: boolean) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { error: "No autenticado" };

  if (complete) {
    const { error } = await supabase
      .from("lesson_progress")
      .upsert({ user_id: user.id, lesson_id: lessonId }, { onConflict: "user_id,lesson_id" });
    if (error) return { error: error.message };
  } else {
    const { error } = await supabase
      .from("lesson_progress")
      .delete()
      .eq("user_id", user.id)
      .eq("lesson_id", lessonId);
    if (error) return { error: error.message };
  }

  revalidatePath(`/aula/${courseSlug}`);
  revalidatePath(`/aula/${courseSlug}/lessons`);
  revalidatePath(`/aula/${courseSlug}/lessons/${lessonId}`);
  revalidatePath("/aula");
  return { error: null };
}
'''

FILES["components/LessonToggle.tsx"] = r'''"use client";

import { useState, useTransition } from "react";
import { CheckCircle2, Circle, Loader2 } from "lucide-react";
import { toggleLesson } from "@/app/aula/actions";

export function LessonToggle({
  lessonId,
  courseSlug,
  initialCompleted,
}: {
  lessonId: string;
  courseSlug: string;
  initialCompleted: boolean;
}) {
  const [completed, setCompleted] = useState(initialCompleted);
  const [pending, startTransition] = useTransition();

  function handleClick() {
    const next = !completed;
    setCompleted(next);
    startTransition(async () => {
      const res = await toggleLesson(lessonId, courseSlug, next);
      if (res?.error) setCompleted(!next);
    });
  }

  return (
    <button
      onClick={handleClick}
      disabled={pending}
      className={`inline-flex items-center gap-2 px-5 py-3 rounded-xl font-semibold transition-all ${
        completed
          ? "bg-emerald-50 text-emerald-700 border border-emerald-200 hover:bg-emerald-100"
          : "bg-paramo-700 text-white hover:bg-paramo-800 shadow-lg shadow-paramo-700/20 hover:-translate-y-0.5"
      } disabled:opacity-60`}
    >
      {pending ? (
        <Loader2 className="w-5 h-5 animate-spin" />
      ) : completed ? (
        <CheckCircle2 className="w-5 h-5" />
      ) : (
        <Circle className="w-5 h-5" />
      )}
      {completed ? "Completada" : "Marcar como completada"}
    </button>
  );
}
'''

FILES["app/aula/[slug]/lessons/[lessonSlug]/page.tsx"] = r'''import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { ArrowLeft, ArrowRight, Clock } from "lucide-react";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { LessonToggle } from "@/components/LessonToggle";

export default async function LessonPage({
  params,
}: {
  params: { slug: string; lessonSlug: string };
}) {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const [{ data: profile }, { data: course }] = await Promise.all([
    supabase.from("profiles").select("full_name, region").eq("id", user.id).single(),
    supabase.from("courses").select("id, slug, title").eq("slug", params.slug).single(),
  ]);

  if (!course) notFound();

  const { data: lessons } = await supabase
    .from("lessons")
    .select("id, slug, title, content, order_index, duration_minutes")
    .eq("course_id", course.id)
    .order("order_index");

  const lesson = (lessons || []).find((l) => l.slug === params.lessonSlug);
  if (!lesson) notFound();

  const idx = lessons!.findIndex((l) => l.id === lesson.id);
  const prev = idx > 0 ? lessons![idx - 1] : null;
  const next = idx < lessons!.length - 1 ? lessons![idx + 1] : null;

  const { data: prog } = await supabase
    .from("lesson_progress")
    .select("id")
    .eq("user_id", user.id)
    .eq("lesson_id", lesson.id)
    .maybeSingle();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar
        user={{
          email: user.email!,
          fullName: profile?.full_name,
          region: profile?.region,
        }}
      />

      <main className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link
          href={`/aula/${course.slug}`}
          className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6 transition"
        >
          <ArrowLeft className="w-4 h-4" /> {course.title}
        </Link>

        <div className="bg-white rounded-2xl p-6 sm:p-10 border border-mist-200 shadow-sm">
          <div className="flex items-center gap-3 text-xs text-mist-500 mb-4">
            <span className="font-semibold uppercase tracking-wider text-paramo-600">
              Leccion {lesson.order_index}
            </span>
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" /> {lesson.duration_minutes} min
            </span>
          </div>

          <h1 className="text-2xl sm:text-3xl font-bold text-paramo-900 text-balance">
            {lesson.title}
          </h1>

          <div
            className="prose prose-paramo mt-8 max-w-none text-mist-700 leading-relaxed prose-headings:text-paramo-900 prose-headings:font-bold prose-h3:mt-6 prose-h3:text-lg prose-p:my-4 prose-ul:my-4 prose-li:my-1 prose-strong:text-paramo-800"
            dangerouslySetInnerHTML={{ __html: lesson.content || "" }}
          />

          <div className="mt-10 pt-6 border-t border-mist-200 flex justify-center">
            <LessonToggle
              lessonId={lesson.id}
              courseSlug={course.slug}
              initialCompleted={!!prog}
            />
          </div>
        </div>

        <div className="mt-6 flex items-center justify-between gap-3">
          {prev ? (
            <Link
              href={`/aula/${course.slug}/lessons/${prev.slug}`}
              className="group flex-1 flex items-center gap-2 p-4 bg-white rounded-xl border border-mist-200 hover:border-paramo-400 transition"
            >
              <ArrowLeft className="w-4 h-4 text-mist-500 group-hover:text-paramo-700 shrink-0" />
              <div className="min-w-0">
                <p className="text-xs text-mist-500">Anterior</p>
                <p className="font-medium text-sm text-paramo-900 truncate">
                  {prev.title}
                </p>
              </div>
            </Link>
          ) : (
            <div className="flex-1" />
          )}

          {next ? (
            <Link
              href={`/aula/${course.slug}/lessons/${next.slug}`}
              className="group flex-1 flex items-center justify-end gap-2 text-right p-4 bg-white rounded-xl border border-mist-200 hover:border-paramo-400 transition"
            >
              <div className="min-w-0">
                <p className="text-xs text-mist-500">Siguiente</p>
                <p className="font-medium text-sm text-paramo-900 truncate">
                  {next.title}
                </p>
              </div>
              <ArrowRight className="w-4 h-4 text-mist-500 group-hover:text-paramo-700 shrink-0" />
            </Link>
          ) : (
            <div className="flex-1" />
          )}
        </div>
      </main>
    </div>
  );
}
'''

FILES["components/Navbar.tsx"] = r'''"use client";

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
'''

FILES["tailwind.config.ts"] = r'''import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        paramo: {
          50: "#f0f9f4", 100: "#dcf0e2", 200: "#bce1c9",
          300: "#8ecaa6", 400: "#5aac7d", 500: "#38905f",
          600: "#27744b", 700: "#205c3e", 800: "#1c4a34",
          900: "#183d2c", 950: "#0b221a",
        },
        mist: {
          50: "#f6f8f9", 100: "#ebeef1", 200: "#d4dbe2",
          300: "#adbcc9", 400: "#8097aa", 500: "#607a90",
          600: "#4c6377", 700: "#3f5161", 800: "#374552",
          900: "#313c46", 950: "#20272e",
        },
      },
      animation: {
        "float-slow": "float 8s ease-in-out infinite",
        "float-slower": "float 12s ease-in-out infinite",
        "fade-up": "fadeUp 0.8s ease-out forwards",
        "pulse-soft": "pulseSoft 3s ease-in-out infinite",
      },
      keyframes: {
        float: {
          "0%, 100%": { transform: "translateY(0px)" },
          "50%": { transform: "translateY(-20px)" },
        },
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(20px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        pulseSoft: {
          "0%, 100%": { opacity: "0.6" },
          "50%": { opacity: "1" },
        },
      },
    },
  },
  plugins: [require("@tailwindcss/typography")],
};
export default config;
'''

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] {path}")

print(f"\nListo. {len(FILES)} archivos recreados correctamente.")
