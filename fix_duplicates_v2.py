import os

for root, dirs, files in os.walk("app"):
    if "node_modules" in root or ".next" in root: continue
    for file in files:
        if file.endswith(".tsx"):
            filepath = os.path.join(root, file)
            with open(filepath, "r", encoding="utf-8") as f:
                lines = f.readlines()
            
            new_lines = []
            prev_line_had_avatar = False
            
            for line in lines:
                # Verificamos si la línea actual contiene avatarUrl
                has_avatar = "avatarUrl:" in line
                
                # Si la línea actual tiene avatarUrl Y la anterior también, la saltamos (la eliminamos)
                if has_avatar and prev_line_had_avatar:
                    continue
                
                new_lines.append(line)
                prev_line_had_avatar = has_avatar
            
            if len(new_lines) != len(lines):
                with open(filepath, "w", encoding="utf-8") as f:
                    f.writelines(new_lines)
                print(f"[OK] Duplicados eliminados en {filepath}")

print("Listo.")
