with open("app/admin/denuncias/page.tsx", "r", encoding="utf-8") as f:
    content = f.read()

# Reemplazar la sintaxis del formulario de retiro por la correcta (.bind)
old_form = '''                      {report.status === 'active' ? (
                        <form action={async () => { "use server"; await removePost(report.id); }}>
                          <button type="submit" className="px-4 py-2 bg-red-600 text-white font-semibold text-sm rounded-lg hover:bg-red-700 transition">
                            Retirar publicación
                          </button>
                        </form>
                      ) : ('''

new_form = '''                      {report.status === 'active' ? (
                        <form action={removePost.bind(null, report.id)}>
                          <button type="submit" className="px-4 py-2 bg-red-600 text-white font-semibold text-sm rounded-lg hover:bg-red-700 transition">
                            Retirar publicación
                          </button>
                        </form>
                      ) : ('''

content = content.replace(old_form, new_form)

with open("app/admin/denuncias/page.tsx", "w", encoding="utf-8") as f:
    f.write(content)

print("[OK] Botón de retirar publicación corregido.")
