with open("components/PostCard.tsx", "r", encoding="utf-8") as f:
    text = f.read()

text = text.replace(
    "currentUser: { id: string; role?: string } | null",
    "currentUser: { id: string; role?: string; avatarUrl?: string | null } | null"
)

with open("components/PostCard.tsx", "w", encoding="utf-8") as f:
    f.write(text)
print("[OK] Tipo de currentUser actualizado en PostCard")
