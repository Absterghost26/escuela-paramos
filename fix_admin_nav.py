import re

with open("components/AppNavbar.tsx", "r") as f:
    content = f.read()

# Insertar el enlace de Admin justo antes de "Mi Perfil"
admin_link = '''
                      {user.role === 'admin' && (
                        <Link href="/admin/denuncias" onClick={() => setMenuOpen(false)} className="w-full text-left px-3 py-2 text-sm text-red-600 font-bold hover:bg-red-50 flex items-center gap-2 transition">
                          <ShieldAlert className="w-4 h-4" /> Moderación
                        </Link>
                      )}
                      <Link href="/perfil"'''
content = content.replace('<Link href="/perfil"', admin_link)

# Importar el icono ShieldAlert
content = content.replace('MapPin, UserCircle', 'MapPin, UserCircle, ShieldAlert')

# Asegurarnos de que el tipo de user soporte role
content = content.replace('region?: string | null', 'region?: string | null; role?: string')

with open("components/AppNavbar.tsx", "w") as f:
    f.write(content)
print("[OK] AppNavbar actualizada con enlace de moderación")
