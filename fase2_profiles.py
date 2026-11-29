import os

FILES = {}

# 1. Auth: Pedir celular en el registro
FILES["components/AuthForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { AlertCircle, Loader2, Mail, Lock, User, MapPin, Phone } from "lucide-react";
import { loginAction, registerAction, type AuthState } from "@/app/(auth)/actions";

function SubmitButton({ label }: { label: string }) {
  const { pending } = useFormStatus();
  return (
    <button type="submit" disabled={pending} className="w-full inline-flex items-center justify-center gap-2 px-6 py-3.5 bg-paramo-700 hover:bg-paramo-800 disabled:opacity-60 text-white font-semibold rounded-xl shadow-lg shadow-paramo-700/20 transition-all hover:-translate-y-0.5">
      {pending ? <><Loader2 className="w-4 h-4 animate-spin" /> Procesando...</> : label}
    </button>
  );
}

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const isLogin = mode === "login";
  const searchParams = useSearchParams();
  const redirectTo = searchParams.get("redirectTo") || "/aula";
  const action = isLogin ? loginAction : registerAction;
  const [state, formAction] = useFormState(action, { error: null });

  return (
    <form action={formAction} className="space-y-4">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}
      {isLogin && <input type="hidden" name="redirectTo" value={redirectTo} />}

      {!isLogin && (
        <>
          <div>
            <label className="block text-sm font-medium text-mist-700 mb-1.5">Nombre completo</label>
            <div className="relative">
              <User className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
              <input name="fullName" type="text" required placeholder="María Chindoy" className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:border-transparent" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-mist-700 mb-1.5">Vereda / municipio</label>
            <div className="relative">
              <MapPin className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
              <input name="region" type="text" required placeholder="Páramo de Santurbán" className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:border-transparent" />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-mist-700 mb-1.5">Celular de contacto (Privado)</label>
            <div className="relative">
              <Phone className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
              <input name="phone" type="tel" required placeholder="Ej: 3001234567" className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:border-transparent" />
            </div>
          </div>
        </>
      )}

      <div>
        <label className="block text-sm font-medium text-mist-700 mb-1.5">Correo electrónico</label>
        <div className="relative">
          <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
          <input name="email" type="email" required placeholder="tu@correo.com" className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:border-transparent" />
        </div>
      </div>
      <div>
        <label className="block text-sm font-medium text-mist-700 mb-1.5">Contraseña</label>
        <div className="relative">
          <Lock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-mist-400" />
          <input name="password" type="password" required minLength={6} placeholder="********" className="w-full pl-10 pr-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:border-transparent" />
        </div>
      </div>

      <div className="pt-2"><SubmitButton label={isLogin ? "Ingresar" : "Crear cuenta"} /></div>
      <p className="text-center text-sm text-mist-600 pt-2">
        {isLogin ? "¿Aún no tienes cuenta? " : "¿Ya tienes cuenta? "}
        <Link href={isLogin ? "/register" : "/login"} className="font-semibold text-paramo-700 hover:underline">{isLogin ? "Regístrate" : "Ingresa"}</Link>
      </p>
    </form>
  );
}
'''

# 2. Auth Actions: Guardar celular en el registro
FILES["app/(auth)/actions.ts"] = r'''"use server";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

export type AuthState = { error: string | null };

export async function loginAction(_prev: AuthState, formData: FormData): Promise<AuthState> {
  const supabase = createClient();
  const email = String(formData.get("email") || "");
  const password = String(formData.get("password") || "");
  const { error } = await supabase.auth.signInWithPassword({ email, password });
  if (error) return { error: error.message };
  revalidatePath("/", "layout");
  redirect(String(formData.get("redirectTo") || "/aula"));
}

export async function registerAction(_prev: AuthState, formData: FormData): Promise<AuthState> {
  const supabase = createClient();
  const email = String(formData.get("email") || "");
  const password = String(formData.get("password") || "");
  const fullName = String(formData.get("fullName") || "");
  const region = String(formData.get("region") || "");
  const phone = String(formData.get("phone") || "");

  if (password.length < 6) return { error: "La contraseña debe tener al menos 6 caracteres." };
  if (!phone) return { error: "El número de celular es obligatorio." };

  const { data: authData, error } = await supabase.auth.signUp({
    email, password, options: { data: { full_name: fullName, region, phone } },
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

# 3. Trigger para guardar el teléfono en profiles
FILES["supabase/update_trigger.sql"] = r'''-- Ejecutar esto en Supabase
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer as $$
begin
  insert into public.profiles (id, full_name, region, phone)
  values (
    new.id,
    coalesce(new.raw_user_meta_data->>'full_name', ''),
    coalesce(new.raw_user_meta_data->>'region', ''),
    coalesce(new.raw_user_meta_data->>'phone', '')
  );
  return new;
end;
$$;'''

# 4. Componente FollowButton
FILES["components/FollowButton.tsx"] = r'''"use client";
import { useState } from "react";
import { createClient } from "@/lib/supabase/client";
import { UserPlus, UserMinus } from "lucide-react";

export function FollowButton({ targetId, initialFollowing, currentUserId }: { targetId: string, initialFollowing: boolean, currentUserId: string }) {
  const [following, setFollowing] = useState(initialFollowing);
  const [loading, setLoading] = useState(false);
  const supabase = createClient();

  async function toggleFollow() {
    setLoading(true);
    if (following) {
      await supabase.from("follows").delete().eq("follower_id", currentUserId).eq("following_id", targetId);
      setFollowing(false);
    } else {
      await supabase.from("follows").insert({ follower_id: currentUserId, following_id: targetId });
      setFollowing(true);
    }
    setLoading(false);
  }

  return (
    <button onClick={toggleFollow} disabled={loading} className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl font-semibold transition ${following ? "bg-mist-200 text-mist-700 hover:bg-mist-300" : "bg-paramo-700 text-white hover:bg-paramo-800 shadow-md shadow-paramo-700/20"}`}>
      {following ? <UserMinus className="w-4 h-4" /> : <UserPlus className="w-4 h-4" />}
      {loading ? "Cargando..." : following ? "Siguiendo" : "Seguir"}
    </button>
  );
}
'''

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory: os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    print(f"[OK] {path}")
