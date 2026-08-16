#!/usr/bin/env python3
# ===================================================================
# Theme Installer for Cinnamon Desktop (Debian / Linux Mint)
# Supports: Windows 11 Acrylic & Default Desktop Themes
# ===================================================================
import os
import sys
import glob
import json
import shutil
import argparse
import subprocess

USER_HOME = os.path.expanduser("~")
THEMES_DIR = os.path.join(USER_HOME, ".themes")
ICONS_DIR = os.path.join(USER_HOME, ".icons")
SCRIPT_DIR = os.path.abspath(os.path.dirname(__file__))

WIN11_SRC = os.path.join(SCRIPT_DIR, "Windows11")
WIN11_LIGHT_SRC = os.path.join(SCRIPT_DIR, "Windows11-Light")
DEFAULT_SRC = os.path.join(SCRIPT_DIR, "Default")
BACKUP_DIR = os.path.join(SCRIPT_DIR, "backups")

def install_theme(theme_name="Windows11", mode="dark"):
    print(f"[*] Installing theme '{theme_name}' ({mode.upper()} mode) for current user...")
    os.makedirs(THEMES_DIR, exist_ok=True)
    os.makedirs(ICONS_DIR, exist_ok=True)

    if theme_name.lower() in ["windows11", "win11"]:
        dest_theme = os.path.join(THEMES_DIR, "Windows11")
        dest_icons = os.path.join(ICONS_DIR, "Windows11-Icons")
        dest_cursors = os.path.join(ICONS_DIR, "Windows11-Cursors")

        # Copy Windows 11 Theme
        if os.path.exists(dest_theme):
            shutil.rmtree(dest_theme)
        shutil.copytree(WIN11_SRC, dest_theme, ignore=shutil.ignore_patterns("icons", "icons.tar.xz", "cursors", "install.py", "wallpapers"))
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

        # Copy Cursors
        if os.path.exists(dest_cursors):
            shutil.rmtree(dest_cursors)
        shutil.copytree(os.path.join(WIN11_SRC, "cursors"), dest_cursors, symlinks=True)
        print(f" [+] Cursors installed to {dest_cursors}")

        apply_windows11_settings("dark")

    elif theme_name.lower() in ["windows11-light", "win11-light"]:
        dest_theme = os.path.join(THEMES_DIR, "Windows11-Light")
        dest_icons = os.path.join(ICONS_DIR, "Windows11-Icons")
        dest_cursors = os.path.join(ICONS_DIR, "Windows11-Light-Cursors")

        # Copy Windows 11 Light Theme
        if os.path.exists(WIN11_LIGHT_SRC):
            if os.path.exists(dest_theme):
                shutil.rmtree(dest_theme)
            shutil.copytree(WIN11_LIGHT_SRC, dest_theme, ignore=shutil.ignore_patterns("icons", "cursors", "install.py", "wallpapers"))
            print(f" [+] Light Theme installed to {dest_theme}")

            # Install Icons
            if os.path.exists(dest_icons):
                shutil.rmtree(dest_icons)
            os.makedirs(dest_icons, exist_ok=True)
            icons_archive = os.path.join(WIN11_SRC, "icons.tar.xz")
            if os.path.exists(icons_archive):
                subprocess.run(["tar", "-xf", icons_archive, "--strip-components=1", "-C", dest_icons], check=True)
            subprocess.run(["gtk-update-icon-cache", "-f", "-t", dest_icons], stderr=subprocess.DEVNULL)
            print(f" [+] Icons installed to {dest_icons}")

            # Copy Light Cursors
            if os.path.exists(os.path.join(WIN11_LIGHT_SRC, "cursors")):
                if os.path.exists(dest_cursors):
                    shutil.rmtree(dest_cursors)
                shutil.copytree(os.path.join(WIN11_LIGHT_SRC, "cursors"), dest_cursors, symlinks=True)
                print(f" [+] Light Cursors installed to {dest_cursors}")

            apply_windows11_settings("light")

    elif theme_name.lower() in ["default", "mint", "standard"]:
        dest_theme = os.path.join(THEMES_DIR, "Default")
        dest_icons = os.path.join(ICONS_DIR, "Default-Icons")
        dest_cursors = os.path.join(ICONS_DIR, "Default-Cursors")

        if os.path.exists(dest_theme):
            shutil.rmtree(dest_theme)
        shutil.copytree(DEFAULT_SRC, dest_theme, ignore=shutil.ignore_patterns("icons", "cursors", "install.py"))
        print(f" [+] Theme installed to {dest_theme}")

        if os.path.exists(dest_icons):
            shutil.rmtree(dest_icons)
        shutil.copytree(os.path.join(DEFAULT_SRC, "icons"), dest_icons)
        print(f" [+] Icons installed to {dest_icons}")

        if os.path.exists(dest_cursors):
            shutil.rmtree(dest_cursors)
        shutil.copytree(os.path.join(DEFAULT_SRC, "cursors"), dest_cursors)
        print(f" [+] Cursors installed to {dest_cursors}")

        apply_default_settings(mode)

def apply_windows11_settings(mode="dark"):
    theme_target = "Windows11-Light" if mode == "light" else "Windows11"
    cursor_name = "Windows11-Light-Cursors" if mode == "light" else "Windows11-Cursors"
    wp_name = "win11_light_bloom.png" if mode == "light" else "win11_dark_bloom.png"
    color_scheme = "prefer-light" if mode == "light" else "prefer-dark"
    
    print(f"[*] Applying Windows 11 ({mode.upper()} mode) configuration to Cinnamon Desktop...")
    
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "gtk-theme", theme_target], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.wm.preferences", "theme", theme_target], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.theme", "name", theme_target], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "icon-theme", "Windows11-Icons"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.interface", "color-scheme", color_scheme], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.interface", "gtk-theme", theme_target], stderr=subprocess.DEVNULL)
    
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", "Adwaita"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", cursor_name], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon", "app-menu-icon-name", "windows11-logo"], stderr=subprocess.DEVNULL)

    # Configure Cinnamon Start Menu Applet Icon
    win11_logo_path = os.path.join(THEMES_DIR, theme_target, "cinnamon", "windows11-logo.svg")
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

    # Setup Wallpapers Collection (w11bk / w11bk_light) and 3-minute Slideshow
    user_pictures_dir = os.path.expanduser("~/Pictures")
    bk_folder_name = "w11bk_light" if mode == "light" else "w11bk"
    user_bk = os.path.join(user_pictures_dir, bk_folder_name)
    src_base = WIN11_LIGHT_SRC if mode == "light" else WIN11_SRC
    src_bk = os.path.join(src_base, "wallpapers", bk_folder_name)
    os.makedirs(user_pictures_dir, exist_ok=True)
    if os.path.exists(src_bk):
        shutil.copytree(src_bk, user_bk, dirs_exist_ok=True)

    # Register in Cinnamon Backgrounds Settings app (user-folders.lst)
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

    # Configure Wallpaper & 3-Minute Slideshow in Cinnamon
    first_wp_name = "01_win11_sapphire_blue_light.png" if mode == "light" else "01_win11_sapphire_blue.png"
    first_wp = os.path.join(user_bk, first_wp_name)
    wp_uri = f"file://{first_wp}" if os.path.exists(first_wp) else f"file://{os.path.join(WIN11_SRC, 'wallpapers', wp_name)}"
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-options", "zoom"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri-dark", wp_uri], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-options", "zoom"], stderr=subprocess.DEVNULL)

    # Enable 3-Minute Slideshow from bk folder
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "image-source", f"directory://{user_bk}"], stderr=subprocess.DEVNULL)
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
            term_bg = "#fbfbfd" if mode == "light" else "#1e1e1e"
            term_fg = "#1f1f1f" if mode == "light" else "#f3f3f3"
            subprocess.run(["gsettings", "set", schema, "background-color", term_bg], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", schema, "foreground-color", term_fg], stderr=subprocess.DEVNULL)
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

def apply_default_settings(mode="dark"):
    gtk_name = "Mint-Y-Dark-Teal" if mode == "dark" else "Mint-Y-Teal"
    cinnamon_theme = "Mint-Y-Dark-Teal" if mode == "dark" else "Mint-Y-Teal"
    
    print(f"[*] Applying Default ({mode.upper()} mode) configuration to Cinnamon Desktop...")
    
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "gtk-theme", gtk_name], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.wm.preferences", "theme", "Mint-Y-Teal"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.theme", "name", cinnamon_theme], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "icon-theme", "Mint-Y-Cyan"], stderr=subprocess.DEVNULL)
    subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", "Bibata-Modern-Classic"], stderr=subprocess.DEVNULL)

    wp_path = os.path.join(DEFAULT_SRC, "wallpapers", "default_wallpaper.jpg")
    if os.path.exists(wp_path):
        wp_uri = f"file://{wp_path}"
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)

    print(" [✓] Default Theme successfully applied!")

def restore_backup():
    restore_script = os.path.join(BACKUP_DIR, "restore_backup.py")
    if os.path.exists(restore_script):
        subprocess.run([sys.executable, restore_script])
    else:
        print("[!] No backup found in backups directory.")

def uninstall(theme_name="all"):
    print(f"[*] Uninstalling theme(s): {theme_name}...")
    if theme_name in ["Windows11", "all"]:
        shutil.rmtree(os.path.join(THEMES_DIR, "Windows11"), ignore_errors=True)
        shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Icons"), ignore_errors=True)
        shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Cursors"), ignore_errors=True)
        shutil.rmtree(os.path.join(ICONS_DIR, "Windows11-Light-Cursors"), ignore_errors=True)
    if theme_name in ["Default", "all"]:
        shutil.rmtree(os.path.join(THEMES_DIR, "Default"), ignore_errors=True)
        shutil.rmtree(os.path.join(ICONS_DIR, "Default-Icons"), ignore_errors=True)
        shutil.rmtree(os.path.join(ICONS_DIR, "Default-Cursors"), ignore_errors=True)
    print(" [✓] Uninstalled successfully.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Theme installer for Cinnamon Desktop")
    parser.add_argument("--theme", choices=["Windows11", "Default"], default="Windows11", help="Theme to install (default: Windows11)")
    parser.add_argument("--light", action="store_true", help="Apply light mode")
    parser.add_argument("--uninstall", action="store_true", help="Uninstall theme files")
    parser.add_argument("--restore-backup", action="store_true", help="Restore theme from backup")
    
    # Compatibility with older positional / legacy calls
    args, unknown = parser.parse_known_args()
    
    if args.restore_backup or "--restore-backup" in sys.argv:
        restore_backup()
    elif args.uninstall or "--uninstall" in sys.argv:
        theme = "Windows11" if "--theme" not in sys.argv else args.theme
        uninstall(theme)
    else:
        mode = "light" if args.light or "--light" in sys.argv else "dark"
        if "--default" in sys.argv or args.theme == "Default":
            theme = "Default"
        elif mode == "light":
            theme = "Windows11-Light"
        else:
            theme = "Windows11"
        install_theme(theme, mode)

