"use server";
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
