import os, re

# Busca bloques <AppNavbar ... user={{ ... }} ... /> y los reescribe limpios
pattern = re.compile(r'<AppNavbar\s+user=\{\{[\s\S]*?\}\}\s*/>')

for root, dirs, files in os.walk("app"):
    if "node_modules" in root or ".next" in root: continue
    for file in files:
        if file.endswith(".tsx"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()

            # Detectamos cómo se llama la variable del perfil en este archivo
            profile_var = "myProfile" if "const { data: myProfile }" in text or "myProfile =" in text else "profile"

            # El bloque limpio y sin duplicados
            clean_navbar = f'''<AppNavbar 
        user={{ 
          email: user.email!, 
          fullName: {profile_var}?.full_name, 
          region: {profile_var}?.region, 
          role: {profile_var}?.role, 
          avatarUrl: {profile_var}?.avatar_url 
        }} 
      />'''

            new_text, count = pattern.subn(clean_navbar, text)

            if count > 0:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_text)
                print(f"[OK] Navbar limpiado en {filepath}")

print("Listo. Todos los Navbars han sido reescritos.")
