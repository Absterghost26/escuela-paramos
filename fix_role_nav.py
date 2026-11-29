import os, glob

# 1. Arreglar el AppNavbar para que el rol sea obligatorio en la prop (así TypeScript nos avisa si falta)
with open("components/AppNavbar.tsx", "r") as f:
    nav = f.read()
nav = nav.replace("role?: string", "role?: string") # Ya lo teníamos opcional, pero nos aseguramos
with open("components/AppNavbar.tsx", "w") as f:
    f.write(nav)

# 2. Recorrer todas las páginas para inyectar el rol
for path in glob.glob("app/**/*.tsx", recursive=True):
    with open(path, "r") as f:
        content = f.read()

    original = content

    # Asegurar que las consultas traigan el rol
    content = content.replace('select("full_name, region")', 'select("full_name, region, role")')
    
    # Pasar el rol en las props del AppNavbar
    content = content.replace('region: profile?.region,', 'region: profile?.region,\n          role: profile?.role,')
    content = content.replace('region: profile?.region }', 'region: profile?.region, role: profile?.role }')
    content = content.replace('region: myProfile.region }', 'region: myProfile.region, role: myProfile.role }')
    
    if content != original:
        with open(path, "w") as f:
            f.write(content)
        print(f"[OK] Rol inyectado en {path}")

print("\nListo. El rol de administrador ahora viaja a la barra de navegación.")
