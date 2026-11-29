import os, re

# Recorrer todos los archivos .tsx
for root, dirs, files in os.walk("app"):
    if "node_modules" in root or ".next" in root: continue
    for file in files:
        if file.endswith(".tsx"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
            
            orig = text
            
            # Eliminar líneas duplicadas consecutivas de avatarUrl
            text = re.sub(r'(avatarUrl: profile\?\.avatar_url,\s*\n\s*)(avatarUrl: profile\?\.avatar_url,)+', r'\1', text)
            text = re.sub(r'(avatarUrl: myProfile\.avatar_url,\s*\n\s*)(avatarUrl: myProfile\.avatar_url,)+', r'\1', text)
            
            if text != orig:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(text)
                print(f"[OK] Deduplicado {filepath}")

print("Listo.")
