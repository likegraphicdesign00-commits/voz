# Clonador de Voz Local (macOS Intel / Monterey)

Aplicación de escritorio para convertir texto a voz usando tus muestras `.wav` o `.mp3` ubicadas en:
`/Users/jorge/Documents/DROPS PARA WEBSITE`

## Compilar en GitHub Actions
1. Sube estos archivos a la raíz de tu repositorio en GitHub (incluyendo la carpeta `.github/workflows/build-macos.yml`).
2. Ve a la pestaña **Actions** -> **Build macOS Intel App** -> **Run workflow**.
3. Al finalizar, descarga el artefacto **ClonadorVoz-macOS-Intel**.
4. Si macOS Monterey bloquea la app al abrirla por primera vez:
   - Haz **clic derecho -> Abrir**, o
   - Ejecuta en Terminal: `xattr -cr /Applications/ClonadorVoz.app`
