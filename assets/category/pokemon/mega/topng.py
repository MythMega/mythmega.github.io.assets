from pathlib import Path
from PIL import Image


def format_size(size_bytes):
    """Formate une taille en octets en Ko ou Mo de manière lisible."""
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} Mo"
    elif size_bytes >= 1024:
        return f"{size_bytes / 1024:.2f} Ko"
    else:
        return f"{size_bytes} octets"


def convert_webp_to_png(optimize=True, compress_level=6):
    root_dir = Path(".")

    # Demande de l'override au lancement
    user_input = input("Voulez-vous écraser (override) les fichiers PNG existants ? (o/n) : ").strip().lower()
    override = user_input in {"o", "oui", "y", "yes"}

    results = []

    print("\n🚀 Début de la conversion récursive de WebP en PNG...\n")

    # Parcours récursif du répertoire courant
    for file_path in root_dir.rglob("*"):
        if file_path.is_file() and file_path.suffix.lower() == ".webp":
            png_path = file_path.with_suffix(".png")

            # Vérification si le PNG existe déjà et si on ne doit pas override
            if not override and png_path.exists():
                try:
                    orig_size = file_path.stat().st_size
                    png_size = png_path.stat().st_size
                    saved_size = orig_size - png_size

                    results.append({
                        "path": str(file_path),
                        "orig_size": orig_size,
                        "png_size": png_size,
                        "saved_size": saved_size,
                    })

                    print(f"⏭️  Ignoré (déjà existant) : {file_path} -> {png_path.name}")
                except Exception as e:
                    print(f"❌ Erreur sur {file_path} : {e}")
                continue

            try:
                # Ouverture et conversion de l'image
                with Image.open(file_path) as img:
                    # Conserve la transparence (RGBA/LA) ou le mode compatible PNG
                    if img.mode not in ("RGB", "RGBA", "L", "LA", "P"):
                        img = img.convert("RGBA")
                    img.save(
                        png_path,
                        "PNG",
                        optimize=optimize,
                        compress_level=compress_level,
                    )

                orig_size = file_path.stat().st_size
                png_size = png_path.stat().st_size
                saved_size = orig_size - png_size

                results.append({
                    "path": str(file_path),
                    "orig_size": orig_size,
                    "png_size": png_size,
                    "saved_size": saved_size,
                })

                print(
                    f"✔ Converti : {file_path} -> {png_path.name} "
                    f"(WebP: {format_size(orig_size)} | PNG: {format_size(png_size)} | Diff: {format_size(saved_size)})"
                )

            except Exception as e:
                print(f"❌ Erreur sur {file_path} : {e}")

    if not results:
        print("\n⚠️ Aucun fichier .webp trouvé dans le répertoire.")
        return

    # Calculs des statistiques
    total_files = len(results)
    total_orig = sum(r["orig_size"] for r in results)
    total_png = sum(r["png_size"] for r in results)
    total_diff = total_orig - total_png

    avg_diff_bytes = total_diff / total_files
    avg_diff_x5 = avg_diff_bytes * 5

    # Affichage du rapport final
    print("\n" + "=" * 55)
    print("📊 RAPPORT DE CONVERSION WEBP -> PNG")
    print("=" * 55)
    print(f"• Nombre total d'images traitées         : {total_files}")
    print(f"• Différence moyenne par fichier         : {format_size(avg_diff_bytes)}")
    print(f"• Différence moyenne pour 5 fichiers (x5): {format_size(avg_diff_x5)}")
    print(f"• Poids total initial (WebP)             : {format_size(total_orig)}")
    print(f"• Poids total si on ne garde que le PNG  : {format_size(total_png)}")
    print(f"• Différence nette (WebP - PNG)          : {format_size(total_diff)}")
    print("=" * 55)


if __name__ == "__main__":
    convert_webp_to_png(optimize=True, compress_level=6)
