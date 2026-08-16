#!/usr/bin/env python3
# ===================================================================
# Windows 11 Acrylic Theme Installer for Cinnamon (Debian 13)
# ===================================================================
import os
import sys
import glob
import json
import shutil
import subprocess

USER_HOME = os.path.expanduser("~")
THEMES_DIR = os.path.join(USER_HOME, ".themes")
ICONS_DIR = os.path.join(USER_HOME, ".icons")

SCRIPT_DIR = os.path.abspath(os.path.dirname(__file__))
if os.path.basename(SCRIPT_DIR) == "Windows11":
    WIN11_SRC = SCRIPT_DIR
else:
    WIN11_SRC = os.path.join(SCRIPT_DIR, "Windows11")

def install_user():
    print("[*] Installing Windows 11 Theme for current user...")
    os.makedirs(THEMES_DIR, exist_ok=True)
    os.makedirs(ICONS_DIR, exist_ok=True)

    dest_theme = os.path.join(THEMES_DIR, "Windows11")
    dest_icons = os.path.join(ICONS_DIR, "Windows11-Icons")
    dest_cursors_dark = os.path.join(ICONS_DIR, "Windows11-Cursors")
    dest_cursors_light = os.path.join(ICONS_DIR, "Windows11-Light-Cursors")

    # Copy Theme
    if os.path.exists(dest_theme):
        shutil.rmtree(dest_theme)
    shutil.copytree(WIN11_SRC, dest_theme, ignore=shutil.ignore_patterns("icons", "cursors", "cursors-light", "install.py"))
    print(f" [+] Theme installed to {dest_theme}")

    # Install Icons
    if os.path.exists(dest_icons):
        shutil.rmtree(dest_icons)
    os.makedirs(dest_icons, exist_ok=True)
    icons_archive = os.path.join(WIN11_SRC, "icons.tar.xz")
    if os.path.exists(icons_archive):
        subprocess.run(["tar", "-xf", icons_archive, "--strip-components=1", "-C", dest_icons], check=True)
    elif os.path.exists(os.path.join(WIN11_SRC, "icons")):
        shutil.copytree(os.path.join(WIN11_SRC, "icons"), dest_icons, symlinks=True, dirs_exist_ok=True)
    subprocess.run(["gtk-update-icon-cache", "-f", "-t", dest_icons], stderr=subprocess.DEVNULL)
    print(f" [+] Icons installed to {dest_icons}")

    # Copy Dark Cursors
    if os.path.exists(dest_cursors_dark):
        shutil.rmtree(dest_cursors_dark)
    shutil.copytree(os.path.join(WIN11_SRC, "cursors"), dest_cursors_dark, symlinks=True)
    print(f" [+] Dark Cursors installed to {dest_cursors_dark}")

    # Copy Light Cursors
    if os.path.exists(os.path.join(WIN11_SRC, "cursors-light")):
        if os.path.exists(dest_cursors_light):
            shutil.rmtree(dest_cursors_light)
        shutil.copytree(os.path.join(WIN11_SRC, "cursors-light"), dest_cursors_light, symlinks=True)
        print(f" [+] Light Cursors installed to {dest_cursors_light}")

def apply_cinnamon_settings(mode="dark"):
    cursor_name = "Windows11-Light-Cursors" if mode == "light" else "Windows11-Cursors"
    wp_name = "win11_light_bloom.png" if mode == "light" else "win11_dark_bloom.png"
    
    print(f"[*] Applying Windows 11 ({mode.upper()} mode) configuration to Cinnamon Desktop...")
    
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "gtk-theme", "Windows11"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.wm.preferences", "theme", "Windows11"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.theme", "name", "Windows11"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "icon-theme", "Windows11-Icons"], stderr=subprocess.DEVNULL)
    
    # Refresh cursor theme
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", "Adwaita"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", cursor_name], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon", "app-menu-icon-name", "windows11-logo"], stderr=subprocess.DEVNULL)

    # Configure Cinnamon Start Menu Applet Icon
    win11_logo_path = os.path.join(THEMES_DIR, "Windows11", "cinnamon", "windows11-logo.svg")
    for menu_cfg in glob.glob(os.path.expanduser("~/.config/cinnamon/spices/menu@cinnamon.org/*.json")):
        try:
            with open(menu_cfg, "r") as f:
                data = json.load(f)
            if "menu-icon" in data:
                data["menu-icon"]["value"] = win11_logo_path if os.path.exists(win11_logo_path) else "windows11-logo"
            if "menu-custom" in data:
                data["menu-custom"]["value"] = True
            with open(menu_cfg, "w") as f:
                json.dump(data, f, indent=4)
        except Exception:
            pass

    # Setup Windows 11 Wallpapers Collection (w11bk) and 3-minute Slideshow
    user_pictures_dir = os.path.expanduser("~/Pictures")
    user_w11bk = os.path.join(user_pictures_dir, "w11bk")
    src_w11bk = os.path.join(WIN11_SRC, "wallpapers", "w11bk")
    os.makedirs(user_pictures_dir, exist_ok=True)
    if os.path.exists(src_w11bk):
        shutil.copytree(src_w11bk, user_w11bk, dirs_exist_ok=True)

    # Register w11bk in Cinnamon Backgrounds Settings app (user-folders.lst)
    cinnamon_bg_config = os.path.expanduser("~/.config/cinnamon/backgrounds")
    os.makedirs(cinnamon_bg_config, exist_ok=True)
    user_folders_file = os.path.join(cinnamon_bg_config, "user-folders.lst")
    existing_folders = set()
    if os.path.exists(user_folders_file):
        with open(user_folders_file, "r") as f:
            existing_folders = {line.strip() for line in f if line.strip()}
    existing_folders.add(user_w11bk)
    with open(user_folders_file, "w") as f:
        f.write("\n".join(sorted(existing_folders)) + "\n")

    # Configure Wallpaper & 3-Minute Slideshow in Cinnamon
    first_wp = os.path.join(user_w11bk, "01_win11_sapphire_blue.png")
    wp_uri = f"file://{first_wp}" if os.path.exists(first_wp) else f"file://{os.path.join(WIN11_SRC, 'wallpapers', wp_name)}"
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-options", "zoom"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri-dark", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-options", "zoom"], stderr=subprocess.DEVNULL)

    # Enable 3-Minute Slideshow from w11bk folder
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "image-source", f"directory://{user_w11bk}"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "delay", "3"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "random-order", "false"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "slideshow-enabled", "true"], stderr=subprocess.DEVNULL)

    # Configure Gnome Terminal Windows 11 Acrylic styling & transparency
    try:
        prof_res = subprocess.run(["gsettings", "get", "org.gnome.Terminal.ProfilesList", "default"], capture_output=True, text=True)
        if prof_res.returncode == 0:
            prof_id = prof_res.stdout.strip().replace("'", "")
            schema = f"org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:{prof_id}/"
            subprocess.run(["gsettings", "set", schema, "use-theme-transparency", "true"], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", schema, "use-transparent-background", "true"], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", schema, "background-transparency-percent", "18"], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", schema, "background-color", "#1e1e1e"], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", schema, "foreground-color", "#f3f3f3"], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", schema, "use-theme-colors", "false"], stderr=subprocess.DEVNULL)
    except Exception:
        pass

    # Ensure nemo-desktop autostarts on login and is currently active
    autostart_dir = os.path.expanduser("~/.config/autostart")
    os.makedirs(autostart_dir, exist_ok=True)
    autostart_file = os.path.join(autostart_dir, "nemo-autostart.desktop")
    if not os.path.exists(autostart_file):
        with open(autostart_file, "w") as f:
            f.write("[Desktop Entry]\nType=Application\nName=Nemo Desktop\nComment=Start Nemo desktop at log in\nExec=nemo-desktop\nOnlyShowIn=X-Cinnamon;CINNAMON;\nNoDisplay=true\nX-GNOME-Autostart-Phase=Desktop\nX-GNOME-AutoRestart=true\n")

    subprocess.Popen(["nemo-desktop"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    subprocess.run(["dbus-send", "--session", "--dest=org.Cinnamon", "--type=method_call", "/org/Cinnamon", "org.Cinnamon.ReloadTheme"], stderr=subprocess.DEVNULL)

    print(f" [✓] Windows 11 Theme successfully applied ({cursor_name} & {wp_name})!")

def uninstall():
    print("[*] Uninstalling Windows 11 Theme...")
    shutil.rmtree(os.path.join(THEMES_DIR, "Windows11"), ignore_errors=True)
    shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Icons"), ignore_errors=True)
    shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Cursors"), ignore_errors=True)
    shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Light-Cursors"), ignore_errors=True)
    print(" [✓] Uninstalled successfully.")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--uninstall":
        uninstall()
    elif len(sys.argv) > 1 and sys.argv[1] == "--light":
        install_user()
        apply_cinnamon_settings("light")
    else:
        install_user()
        apply_cinnamon_settings("dark")
