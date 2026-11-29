import os, re

# Lista de archivos que el build reportó con error
archivos = [
    "app/admin/denuncias/page.tsx",
    "app/aula/[slug]/lessons/[lessonSlug]/page.tsx",
    "app/aula/[slug]/page.tsx",
    "app/aula/page.tsx",
    "app/comunidad/denunciar/page.tsx",
]

# Bloque correcto de AppNavbar (con dobles corchetes)
bloque_correcto = """<AppNavbar 
        user={{ 
          email: user.email!, 
          fullName: profile?.full_name, 
          region: profile?.region, 
          role: profile?.role, 
          avatarUrl: profile?.avatar_url 
        }} 
      />"""

for filepath in archivos:
    if not os.path.exists(filepath):
        print(f"[!] No existe: {filepath}")
        continue
    
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    
    # Reemplazar CUALQUIER bloque <AppNavbar ... /> por el correcto
    # Usamos una expresión regular que captura desde <AppNavbar hasta />
    new_text = re.sub(r'<AppNavbar[\s\S]*?/>', bloque_correcto, text, count=1)
    
    if new_text != text:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_text)
        print(f"[OK] Navbar corregido en {filepath}")
    else:
        print(f"[!] No se encontró AppNavbar en {filepath}")

print("\nListo. Todos los Navbars corregidos.")
