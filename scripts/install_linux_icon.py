"""Show the FindIt logo in the Linux dock / taskbar instead of Flet's default gear.

    python scripts/install_linux_icon.py            # install for the current user
    python scripts/install_linux_icon.py --remove   # undo

Three things are done, all inside the current user's home folder:
  1. The FindIt mark is copied into ~/.local/share/icons/hicolor/<size>/apps/findit.png.
  2. A desktop entry ~/.local/share/applications/com.appveyor.flet.desktop is written.
     GNOME matches the Flet window (app id "com.appveyor.flet") to this file and
     shows its Icon= in the dock. Exec= launches FindIt from this project folder.
  3. The Flet desktop client's bundled data/app_icon.png (the gear) is replaced by
     the FindIt mark, with the original kept next to it as app_icon.flet-original.png.
     This changes the icon drawn in the window itself. It is redone per Flet version.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

PROJECT = Path(__file__).resolve().parent.parent
MARK = PROJECT / "assets" / "logo" / "findit-mark.png"
HOME = Path.home()
ICON_DIR = HOME / ".local" / "share" / "icons" / "hicolor"
APPS_DIR = HOME / ".local" / "share" / "applications"
DESKTOP_FILE = APPS_DIR / "com.appveyor.flet.desktop"
SIZES = (512, 256, 128, 64, 48, 32)


def client_icon_paths():
    """data/app_icon.png of every downloaded Flet desktop client."""
    return list((HOME / ".flet" / "client").glob("*/flet/data/app_icon.png"))


def install():
    if not MARK.exists():
        sys.exit(f"Logo not found: {MARK}  (run: python assets/logo/make_logo.py)")
    source = Image.open(MARK).convert("RGBA")

    for size in SIZES:
        target = ICON_DIR / f"{size}x{size}" / "apps" / "findit.png"
        target.parent.mkdir(parents=True, exist_ok=True)
        source.resize((size, size), Image.LANCZOS).save(target)
    print(f"icons -> {ICON_DIR}/<size>/apps/findit.png")

    python = PROJECT / "venv" / "bin" / "python"
    if not python.exists():
        python = Path(sys.executable)
    APPS_DIR.mkdir(parents=True, exist_ok=True)
    DESKTOP_FILE.write_text(
        "[Desktop Entry]\n"
        "Type=Application\n"
        "Name=FindIt\n"
        "Comment=Smart Lost & Found\n"
        f"Exec={python} {PROJECT / 'main.py'}\n"
        f"Path={PROJECT}\n"
        "Icon=findit\n"
        "Terminal=false\n"
        "Categories=Utility;\n"
        "StartupWMClass=com.appveyor.flet\n"
        "StartupNotify=true\n",
        encoding="utf-8",
    )
    print(f"desktop entry -> {DESKTOP_FILE}")

    for icon in client_icon_paths():
        backup = icon.with_name("app_icon.flet-original.png")
        if not backup.exists():
            shutil.copy2(icon, backup)
        source.resize((256, 256), Image.LANCZOS).save(icon)
        print(f"window icon -> {icon}")

    _refresh_caches()
    print("Done. Restart FindIt to see the new icon.")


def remove():
    for size in SIZES:
        (ICON_DIR / f"{size}x{size}" / "apps" / "findit.png").unlink(missing_ok=True)
    DESKTOP_FILE.unlink(missing_ok=True)
    for icon in client_icon_paths():
        backup = icon.with_name("app_icon.flet-original.png")
        if backup.exists():
            shutil.move(backup, icon)
    _refresh_caches()
    print("FindIt icon removed; Flet defaults restored.")


def _refresh_caches():
    for command in (["update-desktop-database", str(APPS_DIR)],
                    ["gtk-update-icon-cache", "-f", "-t", str(ICON_DIR)]):
        try:
            subprocess.run(command, check=False, capture_output=True)
        except FileNotFoundError:
            pass


if __name__ == "__main__":
    remove() if "--remove" in sys.argv else install()
