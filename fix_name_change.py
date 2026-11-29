import os

# Diccionario de reemplazos
replacements = {
    "Escuela Viva de Páramos": "Escuela Popular",
    "Escuela Viva de Paramos": "Escuela Popular",
    "Escuela Viva": "Escuela Popular",
    "de Páramos": "Comunitaria",
    "de Paramos": "Comunitaria"
}

# Recorrer la carpeta app y components
for root, dirs, files in os.walk("."):
    # Ignorar carpetas que no son de código
    if any(ignored in root for ignored in ["node_modules", ".next", ".git", "supabase"]):
        continue
        
    for file in files:
        if file.endswith(".tsx") or file.endswith(".ts"):
            path = os.path.join(root, file)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()

            original_content = content
            for old_text, new_text in replacements.items():
                content = content.replace(old_text, new_text)

            # Si hubo cambios, guardar el archivo
            if content != original_content:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)
                print(f"[OK] Nombre actualizado en {path}")

print("\nListo. Todos los nombres han sido cambiados a 'Escuela Popular'.")
