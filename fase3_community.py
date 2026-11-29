import os

FILES = {}

# 1. Formulario normal (Limpio)
FILES["components/PostForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { createPost, type ActionState } from "@/app/comunidad/actions";
import { Loader2, AlertCircle } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl transition disabled:opacity-50 mt-2">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Publicar en el foro"}
    </button>
  );
}

export function PostForm() {
  const [state, formAction] = useFormState(createPost, { error: null });
  return (
    <form action={formAction} className="space-y-4">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}
      <input name="title" required placeholder="Titulo de tu publicacion" className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none" />
      <textarea name="content" required rows={4} placeholder="Comparte un saber, una pregunta o coordina una actividad..." className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none resize-none" />
      <SubmitBtn />
    </form>
  );
}
'''

# 2. Nueva página: Formulario de Denuncias
FILES["app/comunidad/denunciar/page.tsx"] = r'''import { redirect } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { AppNavbar } from "@/components/AppNavbar";
import { ReportForm } from "@/components/ReportForm";
import { ArrowLeft, ShieldAlert } from "lucide-react";

export default async function DenunciarPage() {
  const supabase = createClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) redirect("/login?redirectTo=/comunidad/denunciar");

  const { data: profile } = await supabase.from("profiles").select("full_name, region, phone, role").eq("id", user.id).single();

  return (
    <div className="min-h-screen bg-mist-50">
      <AppNavbar user={{ email: user.email!, fullName: profile?.full_name, region: profile?.region, role: profile?.role }} />
      <main className="max-w-2xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <Link href="/comunidad?tab=denuncias" className="inline-flex items-center gap-1.5 text-sm text-mist-600 hover:text-paramo-700 mb-6 transition">
          <ArrowLeft className="w-4 h-4" /> Volver a Comunidad
        </Link>
        <div className="bg-white rounded-2xl border-2 border-red-100 shadow-sm p-6 sm:p-8">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-12 h-12 bg-red-100 rounded-xl flex items-center justify-center">
              <ShieldAlert className="w-6 h-6 text-red-600" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-paramo-900">Canal de Denuncias</h1>
              <p className="text-sm text-mist-600">Esta información será revisada por moderadores.</p>
            </div>
          </div>
          <ReportForm defaultPhone={profile?.phone || ""} />
        </div>
      </main>
    </div>
  );
}
'''

# 3. Componente del Formulario de Denuncia
FILES["components/ReportForm.tsx"] = r'''"use client";
import { useFormState, useFormStatus } from "react-dom";
import { useState } from "react";
import { createReport, type ActionState } from "@/app/comunidad/actions";
import { Loader2, AlertCircle, Upload } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-red-600 hover:bg-red-700 text-white font-bold rounded-xl transition disabled:opacity-50 mt-4">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Publicar Denuncia"}
    </button>
  );
}

export function ReportForm({ defaultPhone }: { defaultPhone: string }) {
  const [state, formAction] = useFormState(createReport, { error: null });

  return (
    <form action={formAction} className="space-y-5">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}

      <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl space-y-3 text-sm text-amber-900">
        <p className="font-semibold">Aviso Legal</p>
        <p className="text-xs">Si se verifica que esta información es falsa o atenta contra la comunidad, se tomarán acciones legales y el perfil será bloqueado permanentemente.</p>
        <label className="flex items-start gap-2 cursor-pointer">
          <input type="checkbox" name="accept_warning" required className="mt-0.5 w-4 h-4 text-amber-600 rounded" />
          <span className="text-xs font-medium">Acepto los términos y asumo la responsabilidad de esta denuncia.</span>
        </label>
      </div>

      <div className="flex items-center gap-2 p-3 bg-mist-50 rounded-xl border border-mist-200">
        <input type="checkbox" id="is_anonymous" name="is_anonymous" className="w-4 h-4 text-paramo-600 rounded" />
        <label htmlFor="is_anonymous" className="text-sm font-medium cursor-pointer">Publicar como Anónimo (tu nombre no será público).</label>
      </div>

      <div>
        <label className="block text-sm font-semibold mb-1">Celular de contacto</label>
        <p className="text-xs text-mist-500 mb-2">Este número solo es visible para los moderadores para verificar la información.</p>
        <input name="contact_phone" type="tel" defaultValue={defaultPhone} required placeholder="Ej: 3001234567" className="w-full px-4 py-3 border border-mist-300 rounded-xl text-sm focus:ring-2 focus:ring-red-500 focus:outline-none" />
      </div>

      <div>
        <label className="block text-sm font-semibold mb-1">Adjuntar evidencia (Foto/Video/PDF)</label>
        <label className="flex items-center justify-center gap-2 px-4 py-6 bg-mist-50 border-2 border-dashed border-mist-300 rounded-xl cursor-pointer hover:border-red-400 transition">
          <Upload className="w-5 h-5 text-mist-400" />
          <span className="text-sm text-mist-600">Subir archivo</span>
          <input type="file" name="attachment" accept="image/*,video/*,.pdf" className="hidden" />
        </label>
      </div>

      <input name="title" required placeholder="Titulo de la denuncia" className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-red-500 focus:outline-none" />
      <textarea name="content" required rows={5} placeholder="Describe detalladamente los hechos, ubicación y personas involucradas..." className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-red-500 focus:outline-none resize-none" />
      
      <SubmitBtn />
    </form>
  );
}
'''

for path, content in FILES.items():
    directory = os.path.dirname(path)
    if directory: os.makedirs(directory, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(content)
    print(f"[OK] {path}")
