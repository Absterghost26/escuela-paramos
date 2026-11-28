"use client";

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
