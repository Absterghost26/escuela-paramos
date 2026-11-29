"use client";
import { useFormState, useFormStatus } from "react-dom";
import { useState } from "react";
import { createPost, type ActionState } from "@/app/comunidad/actions";
import { Loader2, AlertCircle, ShieldAlert, Upload } from "lucide-react";

function SubmitBtn() {
  const { pending } = useFormStatus();
  return (
    <button disabled={pending} className="w-full px-6 py-3 bg-paramo-700 hover:bg-paramo-800 text-white font-semibold rounded-xl transition disabled:opacity-50 mt-2">
      {pending ? <Loader2 className="w-5 h-5 animate-spin mx-auto" /> : "Publicar"}
    </button>
  );
}

export function PostForm() {
  const initialState: ActionState = { error: null };
  const [state, formAction] = useFormState(createPost, initialState);
  const [isReport, setIsReport] = useState(false);

  return (
    <form action={formAction} className="space-y-4">
      {state?.error && (
        <div className="flex items-start gap-2 p-3 bg-red-50 border border-red-200 rounded-xl text-sm text-red-700">
          <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" /><span>{state.error}</span>
        </div>
      )}

      <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-xl cursor-pointer">
        <input type="checkbox" id="is_report" name="is_report" checked={isReport} onChange={(e) => setIsReport(e.target.checked)} className="w-4 h-4 text-red-600 rounded" />
        <label htmlFor="is_report" className="text-sm font-bold text-red-800 flex items-center gap-1.5 cursor-pointer">
          <ShieldAlert className="w-4 h-4" /> Es una denuncia o alerta
        </label>
      </div>

      {isReport && (
        <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl space-y-4 text-sm text-amber-900">
          <p className="font-semibold">Aviso Legal</p>
          <p className="text-xs">Si se verifica que esta información es falsa o atenta contra la comunidad, se tomarán acciones legales y el perfil será bloqueado permanentemente.</p>
          
          <div className="flex items-center gap-2">
            <input type="checkbox" id="accept_warning" name="accept_warning" required className="w-4 h-4 text-amber-600 rounded" />
            <label htmlFor="accept_warning" className="text-xs font-medium cursor-pointer">Acepto los términos y asumo la responsabilidad.</label>
          </div>

          <div className="flex items-center gap-2 pt-2 border-t border-amber-200">
            <input type="checkbox" id="is_anonymous" name="is_anonymous" className="w-4 h-4 text-amber-600 rounded" />
            <label htmlFor="is_anonymous" className="text-xs font-medium cursor-pointer">Publicar como Anónimo (tu nombre no será visible para el público).</label>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1">Celular de contacto (Obligatorio, solo visible para moderadores)</label>
            <input name="contact_phone" type="tel" required={isReport} placeholder="Ej: 3001234567" className="w-full px-3 py-2 border border-amber-300 rounded-lg text-sm" />
          </div>
          
          <div>
            <label className="block text-xs font-semibold mb-1">Adjuntar evidencia (Foto/Video/PDF - Opcional)</label>
            <label className="flex items-center gap-2 px-3 py-2 bg-white border border-amber-300 rounded-lg cursor-pointer hover:bg-amber-100 transition">
              <Upload className="w-4 h-4" />
              <span className="text-xs">Subir archivo</span>
              <input type="file" name="attachment" className="hidden" accept="image/*,video/*,.pdf" />
            </label>
          </div>
        </div>
      )}

      <input name="title" required placeholder="Titulo" className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none" />
      <textarea name="content" required rows={4} placeholder="Describe lo sucedido..." className="w-full px-4 py-3 bg-mist-50 border border-mist-200 rounded-xl text-sm focus:ring-2 focus:ring-paramo-500 focus:outline-none resize-none" />
      
      <SubmitBtn />
    </form>
  );
}
