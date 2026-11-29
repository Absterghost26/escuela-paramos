import os, re

# Recorrer todos los archivos
for root, dirs, files in os.walk("app"):
    if "node_modules" in root or ".next" in root: continue
    for file in files:
        if file.endswith(".tsx"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()

            # Solo procesar archivos que tengan AppNavbar y NO tengan ya el condicional
            if "<AppNavbar" not in text or "user={user ?" in text:
                continue

            # Detectar variable del perfil
            variable = "myProfile" if "myProfile" in text else "profile"

            # Bloque seguro condicional
            bloque_seguro = (
                "<AppNavbar \n"
                "        user={user ? { \n"
                "          email: user.email!, \n"
                f"          fullName: {variable}?.full_name, \n"
                f"          region: {variable}?.region, \n"
                f"          role: {variable}?.role, \n"
                f"          avatarUrl: {variable}?.avatar_url \n"
                "        } : null} \n"
                "      />"
            )

            new_text = re.sub(r'<AppNavbar[\s\S]*?/>', bloque_seguro, text, count=1)

            if new_text != text:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(new_text)
                print(f"[OK] Condicional aplicado en {filepath}")

print("\nListo. Todas las páginas públicas ahora manejan user null.")
