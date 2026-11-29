"use client";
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
