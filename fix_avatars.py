import os

# 1. Arreglar el archivo que dio el error
path = "app/comunidad/denunciar/page.tsx"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()
content = content.replace('select("full_name, region, phone, role")', 'select("full_name, region, phone, role, avatar_url")')
with open(path, "w", encoding="utf-8") as f:
    f.write(content)
print("[OK] Corregido app/comunidad/denunciar/page.tsx")

# 2. Actualizar automáticamente el resto de páginas para que traigan el avatar y lo pasen al Navbar
for root, dirs, files in os.walk("app"):
    if "node_modules" in root or ".next" in root: continue
    for file in files:
        if file.endswith(".tsx"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
            
            orig = text
            
            # Asegurar que avatar_url esté en las consultas a profiles
            text = text.replace('select("full_name, region")', 'select("full_name, region, avatar_url")')
            text = text.replace('select("full_name, region, role")', 'select("full_name, region, role, avatar_url")')
            text = text.replace('select("full_name, region, phone, role")', 'select("full_name, region, phone, role, avatar_url")')
            text = text.replace('select("role, full_name, region")', 'select("role, full_name, region, avatar_url")')
            
            # Inyectar la propiedad avatarUrl en las llamadas a <AppNavbar>
            text = text.replace("region: profile?.region,", "region: profile?.region,\n          avatarUrl: profile?.avatar_url,")
            text = text.replace("region: profile?.region }", "region: profile?.region, avatarUrl: profile?.avatar_url }")
            text = text.replace("region: myProfile.region }", "region: myProfile.region, avatarUrl: myProfile.avatar_url }")
            text = text.replace("role: profile?.role,", "role: profile?.role,\n          avatarUrl: profile?.avatar_url,")
            text = text.replace("role: profile?.role }", "role: profile?.role, avatarUrl: profile?.avatar_url }")
            text = text.replace("role: myProfile.role }", "role: myProfile.role, avatarUrl: myProfile.avatar_url }")

            if text != orig:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(text)
                print(f"[OK] Avatar actualizado en {filepath}")

print("Listo. Todas las páginas ahora traen el avatar.")
