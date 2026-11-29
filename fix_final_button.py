import os

# 1. Restaurar la firma de removePost para que devuelva un objeto (para usarlo en cliente)
with open("app/comunidad/actions.ts", "r", encoding="utf-8") as f:
    content = f.read()
content = content.replace("export async function removePost(postId: string): Promise<void> {", "export async function removePost(postId: string) {")
content = content.replace("if (!user) return;", "if (!user) return { error: \"No autenticado\" };")
content = content.replace("if (profile?.role !== 'admin') return;", "if (profile?.role !== 'admin') return { error: \"No autorizado\" };")
content = content.replace("console.error(\"Error al retirar:\", error.message);\n    return;", "return { error: error.message };")
content = content.replace("revalidatePath(\"/admin/denuncias\");\n}", "revalidatePath(\"/admin/denuncias\");\n  return { error: null };\n}")
with open("app/comunidad/actions.ts", "w", encoding="utf-8") as f:
    f.write(content)
print("[OK] actions.ts ajustado para cliente.")

# 2. Crear el componente RemoveButton
with open("components/RemoveButton.tsx", "w", encoding="utf-8") as f:
    f.write(r'''"use client";
import { useState } from "react";
import { removePost } from "@/app/comunidad/actions";
import { Loader2 } from "lucide-react";

export function RemoveButton({ postId }: { postId: string }) {
  const [loading, setLoading] = useState(false);

  async function handleClick() {
    if (!confirm("¿Estás seguro de retirar esta publicación?")) return;
    setLoading(true);
    const res = await removePost(postId);
    setLoading(false);
    if (res?.error) alert(res.error);
  }

  return (
    <button 
      onClick={handleClick} 
      disabled={loading}
      className="px-4 py-2 bg-red-600 text-white font-semibold text-sm rounded-lg hover:bg-red-700 transition disabled:opacity-50 flex items-center gap-2"
    >
      {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : null}
      {loading ? "Retirando..." : "Retirar publicación"}
    </button>
  );
}
''')
print("[OK] RemoveButton.tsx creado.")

# 3. Actualizar la página de admin para usar el nuevo botón
with open("app/admin/denuncias/page.tsx", "r", encoding="utf-8") as f:
    content = f.read()

# Agregar el import
content = content.replace('import { removePost } from "@/app/comunidad/actions";', 'import { RemoveButton } from "@/components/RemoveButton";')

# Reemplazar el bloque del formulario con el componente
old_form = '''                      {report.status === 'active' ? (
                        <form action={removePost.bind(null, report.id)}>
                          <button type="submit" className="px-4 py-2 bg-red-600 text-white font-semibold text-sm rounded-lg hover:bg-red-700 transition">
                            Retirar publicación
                          </button>
                        </form>
                      ) : ('''
new_form = '''                      {report.status === 'active' ? (
                        <RemoveButton postId={report.id} />
                      ) : ('''

content = content.replace(old_form, new_form)
with open("app/admin/denuncias/page.tsx", "w", encoding="utf-8") as f:
    f.write(content)
print("[OK] app/admin/denuncias/page.tsx actualizado.")
