import re

filepath = "app/comunidad/[id]/page.tsx"
with open(filepath, "r", encoding="utf-8") as f:
    text = f.read()

# Bloque correcto y seguro para cuando el user es nullable
bloque_seguro = """<AppNavbar 
        user={user ? { 
          email: user.email!, 
          fullName: profile?.full_name, 
          region: profile?.region, 
          role: profile?.role, 
          avatarUrl: profile?.avatar_url 
        } : null} 
      />"""

# Reemplazar el bloque actual
new_text = re.sub(r'<AppNavbar[\s\S]*?/>', bloque_seguro, text, count=1)

if new_text != text:
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(new_text)
    print(f"[OK] Navbar condicional aplicado en {filepath}")
else:
    print("[!] No se encontró el bloque.")
