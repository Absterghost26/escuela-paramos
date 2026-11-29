import os, re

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

# Recorrer TODOS los archivos .tsx en la carpeta app
for root, dirs, files in os.walk("app"):
    if "node_modules" in root or ".next" in root: continue
    for file in files:
        if file.endswith(".tsx"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
            
            if "<AppNavbar" not in text:
                continue

            # Detectar si el archivo usa 'myProfile' o 'profile'
            variable = "myProfile" if "myProfile" in text else "profile"
            
            # Crear el bloque específico para este archivo
            bloque_ajustado = bloque_correcto.replace("profile?", f"{variable}?")

            # Reemplazar CUALQUIER etiqueta <AppNavbar ... />
            new_text = re.sub(r'<AppNavbar[\s\S]*?/>', bloque_ajustado, text)
            
            if new_text != text:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_text)
                print(f"[OK] Navbar corregido en {filepath}")

print("\nListo. Todos los Navbars de la aplicación han sido reconstruidos.")
