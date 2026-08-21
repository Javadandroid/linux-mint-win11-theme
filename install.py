#!/usr/bin/env python3
# ===================================================================
# Windows 11 Fluent Acrylic Theme Installer for Cinnamon Desktop (Linux Mint)
# ===================================================================
import os
import sys
import glob
import json
import shutil
import argparse
import subprocess
import urllib.request

USER_HOME = os.path.expanduser("~")
THEMES_DIR = os.path.join(USER_HOME, ".themes")
ICONS_DIR = os.path.join(USER_HOME, ".icons")
SCRIPT_DIR = os.path.abspath(os.path.dirname(__file__))

WIN11_SRC = os.path.join(SCRIPT_DIR, "Windows11")
BACKUP_DIR = os.path.join(SCRIPT_DIR, "backups")

def install_theme(theme_name="Windows11", mode="dark"):
    print(f"[*] Installing theme '{theme_name}' ({mode.upper()} mode) for current user...")
    os.makedirs(THEMES_DIR, exist_ok=True)
    os.makedirs(ICONS_DIR, exist_ok=True)

    dest_theme = os.path.join(THEMES_DIR, "Windows11")
    dest_icons = os.path.join(ICONS_DIR, "Windows11-Icons")
    dest_cursors = os.path.join(ICONS_DIR, "Windows11-Cursors")

    # 1. Copy Windows 11 Theme
    if os.path.exists(dest_theme):
        shutil.rmtree(dest_theme)
    shutil.copytree(WIN11_SRC, dest_theme, ignore=shutil.ignore_patterns("icons", "icons.tar.xz", "cursors", "install.py", "wallpapers"))
    print(f" [+] Theme installed to {dest_theme}")

    # Ensure acrylic noise texture is present
    noise_src = os.path.join(WIN11_SRC, "cinnamon", "acrylic-noise.png")
    if os.path.exists(noise_src):
        shutil.copy2(noise_src, os.path.join(dest_theme, "cinnamon", "acrylic-noise.png"))

    # 2. Install Icons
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

    # 3. Copy Cursors
    if os.path.exists(dest_cursors):
        shutil.rmtree(dest_cursors)
    shutil.copytree(os.path.join(WIN11_SRC, "cursors"), dest_cursors, symlinks=True)
    print(f" [+] Cursors installed to {dest_cursors}")

    apply_windows11_settings(mode)

def apply_windows11_settings(mode="dark"):
    gtk_name = "Windows11"
    cinnamon_theme = "Windows11"
    icon_name = "Windows11-Icons"
    cursor_name = "Windows11-Cursors"
    wp_name = "win11_dark_bloom.png"
    bk_folder_name = "w11bk"

    print(f"[*] Applying Windows 11 ({mode.upper()} mode) configuration to Cinnamon Desktop...")

    # GSettings for Themes
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "gtk-theme", gtk_name], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.wm.preferences", "theme", gtk_name], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.theme", "name", cinnamon_theme], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "icon-theme", icon_name], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", cursor_name], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon", "app-menu-icon-name", "windows11-logo"], stderr=subprocess.DEVNULL)

    # Cinnamon Menu Applet Icon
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

    # Hardware GLSL Blur Pipeline Configuration (BlurCinnamon)
    try:
        ext_dir = os.path.expanduser("~/.local/share/cinnamon/extensions")
        blur_dir = os.path.join(ext_dir, "BlurCinnamon@klangman")
        if not os.path.exists(blur_dir):
            os.makedirs(ext_dir, exist_ok=True)
            zip_path = "/tmp/BlurCinnamon.zip"
            urllib.request.urlretrieve("https://cinnamon-spices.linuxmint.com/files/extensions/BlurCinnamon@klangman.zip", zip_path)
            subprocess.run(["unzip", "-q", "-o", zip_path, "-d", ext_dir], check=True)

        subprocess.run(["gsettings", "set", "org.cinnamon", "enabled-extensions", "['BlurCinnamon@klangman']"], stderr=subprocess.DEVNULL)

        cfg_path = os.path.expanduser("~/.config/cinnamon/spices/BlurCinnamon@klangman/BlurCinnamon@klangman.json")
        if os.path.exists(cfg_path):
            with open(cfg_path, "r") as f:
                data = json.load(f)
            def set_val(k, v):
                if k in data and isinstance(data[k], dict) and "value" in data[k]:
                    data[k]["value"] = v
                else:
                    data[k] = v

            # Panels & Popups (Dual Kawase, 0% CPU lag)
            set_val("enable-panels-effects", True)
            set_val("allow-transparent-color-panels", True)
            set_val("panels-blurType", 8)
            set_val("panels-radius", 8)
            set_val("panels-saturation", 130)
            set_val("panels-opacity", 45)

            set_val("popup-panel-menu-effects", True)
            set_val("popup-applet-menu-effects", True)
            set_val("popup-title-menu-effects", True)
            set_val("allow-transparent-color-popup", True)
            set_val("popup-blurType", 8)
            set_val("popup-radius", 10)
            set_val("popup-saturation", 130)
            set_val("popup-opacity", 45)

            set_val("enable-window-effects", False)
            set_val("windows-titlebar-blur", False)

            with open(cfg_path, "w") as f:
                json.dump(data, f, indent=4)
    except Exception as e:
        print(f" [!] Note on blur configuration: {e}")

    # Copy Wallpapers & configure 3-Minute Slideshow
    user_pictures_dir = os.path.expanduser("~/Pictures")
    user_bk = os.path.join(user_pictures_dir, bk_folder_name)
    src_bk = os.path.join(WIN11_SRC, "wallpapers", bk_folder_name)
    os.makedirs(user_pictures_dir, exist_ok=True)
    if os.path.exists(src_bk):
        shutil.copytree(src_bk, user_bk, dirs_exist_ok=True)

    # Register in Cinnamon Backgrounds Settings app
    cinnamon_bg_config = os.path.expanduser("~/.config/cinnamon/backgrounds")
    os.makedirs(cinnamon_bg_config, exist_ok=True)
    user_folders_file = os.path.join(cinnamon_bg_config, "user-folders.lst")
    existing_folders = set()
    if os.path.exists(user_folders_file):
        with open(user_folders_file, "r") as f:
            existing_folders = {line.strip() for line in f if line.strip()}
    existing_folders.add(user_bk)
    with open(user_folders_file, "w") as f:
        f.write("\n".join(sorted(existing_folders)) + "\n")

    # Set initial Wallpaper
    first_wp = os.path.join(user_bk, "01_win11_sapphire_blue.png")
    wp_uri = f"file://{first_wp}" if os.path.exists(first_wp) else f"file://{os.path.join(WIN11_SRC, 'wallpapers', wp_name)}"
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-options", "zoom"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri-dark", wp_uri], stderr=subprocess.DEVNULL)

    # Enable 3-Minute Slideshow
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "image-source", f"directory://{user_bk}"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "delay", "3"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "slideshow-enabled", "true"], stderr=subprocess.DEVNULL)

    # Terminal transparency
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

    # Ensure nemo-desktop autostarts
    autostart_dir = os.path.expanduser("~/.config/autostart")
    os.makedirs(autostart_dir, exist_ok=True)
    autostart_file = os.path.join(autostart_dir, "nemo-autostart.desktop")
    if not os.path.exists(autostart_file):
        with open(autostart_file, "w") as f:
            f.write("[Desktop Entry]\nType=Application\nName=Nemo Desktop\nComment=Start Nemo desktop at log in\nExec=nemo-desktop\nOnlyShowIn=X-Cinnamon;CINNAMON;\nNoDisplay=true\nX-GNOME-Autostart-Phase=Desktop\nX-GNOME-AutoRestart=true\n")

    subprocess.Popen(["nemo-desktop"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    subprocess.run(["dbus-send", "--session", "--dest=org.Cinnamon", "--type=method_call", "/org/Cinnamon", "org.Cinnamon.ReloadTheme"], stderr=subprocess.DEVNULL)

    print(" [✓] Windows 11 Fluent Acrylic Theme successfully applied!")

def restore_backup():
    restore_script = os.path.join(BACKUP_DIR, "restore_backup.py")
    if os.path.exists(restore_script):
        subprocess.run([sys.executable, restore_script])
    else:
        print("[*] Restoring default Mint desktop theme...")
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "gtk-theme", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.wm.preferences", "theme", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.theme", "name", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "icon-theme", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", "DMZ-White"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "slideshow-enabled", "false"], stderr=subprocess.DEVNULL)
        subprocess.run(["dbus-send", "--session", "--dest=org.Cinnamon", "--type=method_call", "/org/Cinnamon", "org.Cinnamon.ReloadTheme"], stderr=subprocess.DEVNULL)
        print(" [✓] Restored default desktop theme.")

def uninstall():
    print("[*] Uninstalling Windows 11 theme files...")
    shutil.rmtree(os.path.join(THEMES_DIR, "Windows11"), ignore_errors=True)
    shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Icons"), ignore_errors=True)
    shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Cursors"), ignore_errors=True)
    restore_backup()
    print(" [✓] Uninstalled successfully.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Windows 11 Theme Installer for Cinnamon Desktop")
    parser.add_argument("--light", action="store_true", help="Apply light mode")
    parser.add_argument("--uninstall", action="store_true", help="Uninstall theme files")
    parser.add_argument("--restore-backup", action="store_true", help="Restore default theme")

    args, unknown = parser.parse_known_args()

    if args.restore_backup or "--restore-backup" in sys.argv:
        restore_backup()
    elif args.uninstall or "--uninstall" in sys.argv:
        uninstall()
    else:
        mode = "light" if args.light or "--light" in sys.argv else "dark"
        install_theme("Windows11", mode)
