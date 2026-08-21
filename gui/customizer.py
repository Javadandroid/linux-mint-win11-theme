#!/usr/bin/env python3
"""
Windows 11 Fluent Acrylic Theme Customizer & Installer
100% Pure Native Python + GTK 3 (No HTML / No WebKit / No Web Server)
"""
import os
import sys
import glob
import json
import shutil
import argparse
import subprocess
import urllib.request

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gtk, Gdk, GdkPixbuf, GLib

SCRIPT_DIR = os.path.abspath(os.path.dirname(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
USER_HOME = os.path.expanduser("~")
THEMES_DIR = os.path.join(USER_HOME, ".themes")
ICONS_DIR = os.path.join(USER_HOME, ".icons")
WIN11_SRC = os.path.join(PROJECT_ROOT, "Windows11")

GTK_CUSTOM_CSS = """
window.fluent-window {
    background-color: #12161f;
    color: #ffffff;
}

.fluent-header {
    background-color: #1a202c;
    border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    padding: 10px;
}

.card-box {
    background-color: rgba(26, 32, 44, 0.75);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 12px;
    padding: 14px;
}

.card-title {
    font-size: 15px;
    font-weight: bold;
    color: #ffffff;
}

.sub-title {
    font-size: 11px;
    color: rgba(255, 255, 255, 0.65);
}

.layer-row {
    background-color: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 6px 10px;
}

.layer-row-master {
    background-color: rgba(0, 120, 212, 0.15);
    border: 1px solid rgba(96, 205, 255, 0.35);
    border-radius: 8px;
    padding: 8px 10px;
}

.sub-blur-box {
    background-color: rgba(0, 0, 0, 0.25);
    border-left: 3px solid #0078d4;
    border-radius: 0 8px 8px 0;
    padding: 8px 12px;
    margin-left: 8px;
}

.btn-primary {
    background: linear-gradient(180deg, #0086ea 0%, #0078d4 100%);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 8px;
    color: #ffffff;
    font-weight: bold;
    font-size: 13px;
    padding: 10px 16px;
}
.btn-primary:hover {
    background: linear-gradient(180deg, #1094f8 0%, #0086ea 100%);
}

.btn-secondary {
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 8px;
    color: rgba(255, 255, 255, 0.85);
    font-size: 12px;
    padding: 8px 12px;
}
.btn-secondary:hover {
    background-color: rgba(255, 255, 255, 0.15);
    color: #ffffff;
}

.preview-container {
    background-color: #0b0e14;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    padding: 12px;
}

.preview-headerbar {
    background-color: rgba(30, 30, 38, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 8px;
    padding: 6px 12px;
}

.preview-menu {
    background-color: rgba(22, 22, 28, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 10px;
    padding: 10px;
}

.preview-popup {
    background-color: rgba(22, 22, 28, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 8px;
    padding: 6px 10px;
}

.preview-taskbar {
    background-color: rgba(20, 20, 26, 0.85);
    border-top: 1px solid rgba(255, 255, 255, 0.22);
    padding: 6px 14px;
}

.taskbar-active-btn {
    background-color: rgba(255, 255, 255, 0.12);
    border-bottom: 2px solid #60cdff;
    border-radius: 4px;
    padding: 4px 8px;
}
"""

def perform_theme_install(mode="dark", wallpaper="01_win11_sapphire_blue.png", slideshow=True,
                          blur_taskbar=True, blur_menu=True, blur_popups=True, blur_windows=False,
                          blur_radius=10, tint_opacity=45):
    logs = []
    def log(msg):
        print(f"[*] {msg}")
        logs.append(msg)

    try:
        log(f"Installing Windows 11 Acrylic Theme ({mode.upper()} mode)...")
        os.makedirs(THEMES_DIR, exist_ok=True)
        os.makedirs(ICONS_DIR, exist_ok=True)

        dest_theme = os.path.join(THEMES_DIR, "Windows11")
        dest_icons = os.path.join(ICONS_DIR, "Windows11-Icons")
        dest_cursors = os.path.join(ICONS_DIR, "Windows11-Cursors")

        # 1. Copy Theme
        if os.path.exists(dest_theme):
            shutil.rmtree(dest_theme)
        shutil.copytree(WIN11_SRC, dest_theme, ignore=shutil.ignore_patterns("icons", "icons.tar.xz", "cursors", "install.py", "wallpapers"))
        log(f"Theme installed to {dest_theme}")

        # Ensure noise texture is in place
        noise_src = os.path.join(WIN11_SRC, "cinnamon", "acrylic-noise.png")
        if os.path.exists(noise_src):
            shutil.copy2(noise_src, os.path.join(dest_theme, "cinnamon", "acrylic-noise.png"))

        # 2. Install Icons
        if not os.path.exists(dest_icons) or len(os.listdir(dest_icons)) == 0:
            os.makedirs(dest_icons, exist_ok=True)
            icons_archive = os.path.join(WIN11_SRC, "icons.tar.xz")
            if os.path.exists(icons_archive):
                subprocess.run(["tar", "-xf", icons_archive, "--strip-components=1", "-C", dest_icons], check=True)
            elif os.path.exists(os.path.join(WIN11_SRC, "icons")):
                shutil.copytree(os.path.join(WIN11_SRC, "icons"), dest_icons, symlinks=True, dirs_exist_ok=True)
            subprocess.run(["gtk-update-icon-cache", "-f", "-t", dest_icons], stderr=subprocess.DEVNULL)
            log("Windows 11 Icons extracted and cached.")

        # 3. Install Cursors
        if not os.path.exists(dest_cursors):
            shutil.copytree(os.path.join(WIN11_SRC, "cursors"), dest_cursors, symlinks=True)
            log("Windows 11 Cursors installed.")

        # 4. Configure Wallpaper & Slideshow
        user_pictures_dir = os.path.expanduser("~/Pictures")
        user_w11bk = os.path.join(user_pictures_dir, "w11bk")
        src_w11bk = os.path.join(WIN11_SRC, "wallpapers", "w11bk")
        os.makedirs(user_pictures_dir, exist_ok=True)
        if os.path.exists(src_w11bk):
            shutil.copytree(src_w11bk, user_w11bk, dirs_exist_ok=True)

        selected_wp_path = os.path.join(user_w11bk, wallpaper) if wallpaper else os.path.join(user_w11bk, "01_win11_sapphire_blue.png")
        if not os.path.exists(selected_wp_path):
            selected_wp_path = os.path.join(WIN11_SRC, "wallpapers", "win11_dark_bloom.png")

        wp_uri = f"file://{selected_wp_path}"
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-options", "zoom"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri", wp_uri], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri-dark", wp_uri], stderr=subprocess.DEVNULL)

        if slideshow:
            subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "image-source", f"directory://{user_w11bk}"], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "delay", "3"], stderr=subprocess.DEVNULL)
            subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "slideshow-enabled", "true"], stderr=subprocess.DEVNULL)
            log("3-Minute Wallpaper Slideshow enabled.")
        else:
            subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "slideshow-enabled", "false"], stderr=subprocess.DEVNULL)

        # 5. Configure Blur Extension (BlurCinnamon) with Modular Choices
        any_blur = blur_taskbar or blur_menu or blur_popups or blur_windows
        if any_blur:
            ext_dir = os.path.expanduser("~/.local/share/cinnamon/extensions")
            blur_dir = os.path.join(ext_dir, "BlurCinnamon@klangman")
            if not os.path.exists(blur_dir):
                os.makedirs(ext_dir, exist_ok=True)
                zip_path = "/tmp/BlurCinnamon.zip"
                try:
                    urllib.request.urlretrieve("https://cinnamon-spices.linuxmint.com/files/extensions/BlurCinnamon@klangman.zip", zip_path)
                    subprocess.run(["unzip", "-q", "-o", zip_path, "-d", ext_dir], check=True)
                except Exception as e:
                    log(f"Note on blur download: {e}")

            subprocess.run(["gsettings", "set", "org.cinnamon", "enabled-extensions", "['BlurCinnamon@klangman']"], stderr=subprocess.DEVNULL)

            cfg_path = os.path.expanduser("~/.config/cinnamon/spices/BlurCinnamon@klangman/BlurCinnamon@klangman.json")
            if os.path.exists(cfg_path):
                try:
                    with open(cfg_path, "r") as f:
                        data = json.load(f)
                    def set_val(k, v):
                        if k in data and isinstance(data[k], dict) and "value" in data[k]:
                            data[k]["value"] = v
                        else:
                            data[k] = v

                    set_val("enable-panels-effects", bool(blur_taskbar))
                    set_val("allow-transparent-color-panels", bool(blur_taskbar))
                    set_val("panels-blurType", 8)  # Dual Kawase
                    set_val("panels-radius", int(blur_radius))
                    set_val("panels-saturation", 130)
                    set_val("panels-opacity", int(tint_opacity))

                    set_val("popup-panel-menu-effects", bool(blur_popups))
                    set_val("popup-applet-menu-effects", bool(blur_popups))
                    set_val("popup-title-menu-effects", bool(blur_menu))
                    set_val("allow-transparent-color-popup", bool(blur_popups or blur_menu))
                    set_val("popup-blurType", 8)
                    set_val("popup-radius", int(blur_radius))
                    set_val("popup-saturation", 130)
                    set_val("popup-opacity", int(tint_opacity))

                    set_val("windows-titlebar-blur", bool(blur_windows))
                    set_val("enable-window-effects", bool(blur_windows))

                    with open(cfg_path, "w") as f:
                        json.dump(data, f, indent=4)
                    log(f"GLSL Blur Pipeline configured (Taskbar: {blur_taskbar}, Menu: {blur_menu}, Popups: {blur_popups}, Windows: {blur_windows}).")
                except Exception as e:
                    log(f"Note on blur config: {e}")
        else:
            subprocess.run(["gsettings", "set", "org.cinnamon", "enabled-extensions", "[]"], stderr=subprocess.DEVNULL)
            log("Blur effects disabled as requested.")

        # 6. Apply Cinnamon Desktop GSettings
        cursor_name = "Windows11-Cursors"
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "gtk-theme", "Windows11"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.wm.preferences", "theme", "Windows11"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.theme", "name", "Windows11"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "icon-theme", "Windows11-Icons"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", cursor_name], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon", "app-menu-icon-name", "windows11-logo"], stderr=subprocess.DEVNULL)

        # 7. Start menu applet icon
        win11_logo_path = os.path.join(dest_theme, "cinnamon", "windows11-logo.svg")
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

        # 8. Terminal transparency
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

        # 9. Reload Cinnamon
        subprocess.run(["dbus-send", "--session", "--dest=org.Cinnamon", "--type=method_call", "/org/Cinnamon", "org.Cinnamon.ReloadTheme"], stderr=subprocess.DEVNULL)
        log("Windows 11 Fluent Acrylic Theme successfully applied!")
        return True, logs
    except Exception as e:
        log(f"Error during installation: {e}")
        return False, logs

def perform_restore_defaults():
    try:
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "gtk-theme", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.wm.preferences", "theme", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.theme", "name", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "icon-theme", "Mint-Y-Dark"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.interface", "cursor-theme", "DMZ-White"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background.slideshow", "slideshow-enabled", "false"], stderr=subprocess.DEVNULL)
        subprocess.run(["dbus-send", "--session", "--dest=org.Cinnamon", "--type=method_call", "/org/Cinnamon", "org.Cinnamon.ReloadTheme"], stderr=subprocess.DEVNULL)
        return True, ["Restored default Mint desktop theme."]
    except Exception as e:
        return False, [f"Error restoring defaults: {e}"]

class Win11CustomizerWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title="Windows 11 Fluent Acrylic Customizer (Native GTK)")
        self.set_default_size(980, 680)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.get_style_context().add_class("fluent-window")

        # Load Custom CSS
        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(GTK_CUSTOM_CSS.encode())
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        self.wallpapers = [
            ("01_win11_sapphire_blue.png", "Sapphire Blue"),
            ("02_win11_magenta_purple.png", "Magenta Purple"),
            ("03_win11_emerald_teal.png", "Emerald Teal"),
            ("04_win11_sunset_amber.png", "Sunset Amber"),
            ("05_win11_crimson_ruby.png", "Crimson Ruby"),
            ("06_win11_amethyst_violet.png", "Amethyst Violet"),
            ("07_win11_cyber_cyan.png", "Cyber Cyan"),
            ("08_win11_aurora_green.png", "Aurora Green"),
            ("09_win11_golden_obsidian.png", "Golden Obsidian"),
            ("10_win11_ice_platinum.png", "Ice Platinum"),
        ]
        self.selected_wallpaper = "01_win11_sapphire_blue.png"

        # Main Layout Box
        main_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(main_vbox)

        # Header Bar
        header = Gtk.HeaderBar()
        header.set_show_close_button(True)
        header.set_title("Windows 11 Theme Customizer")
        header.set_subtitle("Fluent Acrylic Engine for Linux Mint")
        self.set_titlebar(header)

        # Content Horizontal Panes
        content_hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        content_hbox.set_margin_start(16)
        content_hbox.set_margin_end(16)
        content_hbox.set_margin_top(16)
        content_hbox.set_margin_bottom(16)
        main_vbox.pack_start(content_hbox, True, True, 0)

        # ==========================================
        # LEFT PANE: Controls & Layers
        # ==========================================
        left_scrolled = Gtk.ScrolledWindow()
        left_scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        left_scrolled.set_size_request(460, -1)
        content_hbox.pack_start(left_scrolled, False, False, 0)

        left_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        left_scrolled.add(left_vbox)

        # Card 1: Wallpaper Palette
        wp_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        wp_card.get_style_context().add_class("card-box")
        left_vbox.pack_start(wp_card, False, False, 0)

        wp_title_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        wp_title = Gtk.Label(label="Wallpaper Edition (10 Bloom Variations):")
        wp_title.get_style_context().add_class("card-title")
        wp_title_box.pack_start(wp_title, False, False, 0)
        self.wp_label = Gtk.Label(label="Sapphire Blue")
        self.wp_label.set_markup("<span color='#60cdff'><b>Sapphire Blue</b></span>")
        wp_title_box.pack_end(self.wp_label, False, False, 0)
        wp_card.pack_start(wp_title_box, False, False, 0)

        # Combo Box for Wallpapers
        self.wp_combo = Gtk.ComboBoxText()
        for filename, name in self.wallpapers:
            self.wp_combo.append(filename, name)
        self.wp_combo.set_active(0)
        self.wp_combo.connect("changed", self.on_wallpaper_changed)
        wp_card.pack_start(self.wp_combo, False, False, 0)

        # Card 2: 5 Acrylic Layers & Modular Components
        layers_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        layers_card.get_style_context().add_class("card-box")
        left_vbox.pack_start(layers_card, False, False, 0)

        layers_title = Gtk.Label(label="5-Layer Acrylic Material Controls:")
        layers_title.get_style_context().add_class("card-title")
        layers_title.set_xalign(0)
        layers_card.pack_start(layers_title, False, False, 0)

        # Layer 1 Toggle
        self.sw_layer1 = self.create_layer_row(layers_card, "Layer 1: Wallpaper & Background Base", True, self.on_preview_update)

        # Layer 2 Master Toggle
        self.sw_layer2_master = self.create_layer_row(layers_card, "Layer 2 (Master): Gaussian Blur & Saturation", True, self.on_layer2_master_toggled, is_master=True)

        # Layer 2 Sub-components Box
        self.sub_blur_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.sub_blur_box.get_style_context().add_class("sub-blur-box")
        layers_card.pack_start(self.sub_blur_box, False, False, 0)

        self.sw_blur_taskbar = self.create_sub_row(self.sub_blur_box, "🔹 Taskbar (Panel) Blur", True, self.on_preview_update)
        self.sw_blur_menu = self.create_sub_row(self.sub_blur_box, "🔹 Start Menu & Search Blur", True, self.on_preview_update)
        self.sw_blur_popups = self.create_sub_row(self.sub_blur_box, "🔹 Quick Settings & Applet Popups", True, self.on_preview_update)
        self.sw_blur_windows = self.create_sub_row(self.sub_blur_box, "🔹 Window Titlebars Blur", False, self.on_preview_update)

        # Layer 3, 4, 5 Toggles
        self.sw_layer3 = self.create_layer_row(layers_card, "Layer 3: Exclusion Blend (Contrast)", True, self.on_preview_update)
        self.sw_layer4 = self.create_layer_row(layers_card, "Layer 4: Tint & Specular Gradient", True, self.on_preview_update)
        self.sw_layer5 = self.create_layer_row(layers_card, "Layer 5: Tiled Micro-Noise Texture", True, self.on_preview_update)
        self.sw_slideshow = self.create_layer_row(layers_card, "Slideshow: 3-Minute Wallpaper Rotation", True, self.on_preview_update)

        # Card 3: Sliders for Fine Tuning
        sliders_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        sliders_card.get_style_context().add_class("card-box")
        left_vbox.pack_start(sliders_card, False, False, 0)

        # Blur Slider
        blur_lbl_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        blur_lbl = Gtk.Label(label="Blur Intensity (Radius):")
        self.blur_val_lbl = Gtk.Label(label="10px")
        blur_lbl_box.pack_start(blur_lbl, False, False, 0)
        blur_lbl_box.pack_end(self.blur_val_lbl, False, False, 0)
        sliders_card.pack_start(blur_lbl_box, False, False, 0)

        self.scale_blur = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 30, 1)
        self.scale_blur.set_value(10)
        self.scale_blur.connect("value-changed", self.on_slider_blur_changed)
        sliders_card.pack_start(self.scale_blur, False, False, 0)

        # Tint Slider
        tint_lbl_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        tint_lbl = Gtk.Label(label="Glass Translucency Opacity:")
        self.tint_val_lbl = Gtk.Label(label="45%")
        tint_lbl_box.pack_start(tint_lbl, False, False, 0)
        tint_lbl_box.pack_end(self.tint_val_lbl, False, False, 0)
        sliders_card.pack_start(tint_lbl_box, False, False, 0)

        self.scale_tint = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 15, 90, 1)
        self.scale_tint.set_value(45)
        self.scale_tint.connect("value-changed", self.on_slider_tint_changed)
        sliders_card.pack_start(self.scale_tint, False, False, 0)

        # ==========================================
        # RIGHT PANE: Live GTK Dynamic Preview & Deploy
        # ==========================================
        right_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        content_hbox.pack_start(right_vbox, True, True, 0)

        preview_card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        preview_card.get_style_context().add_class("card-box")
        right_vbox.pack_start(preview_card, True, True, 0)

        preview_title = Gtk.Label(label="Live GTK Desktop Preview")
        preview_title.get_style_context().add_class("card-title")
        preview_title.set_xalign(0)
        preview_card.pack_start(preview_title, False, False, 0)

        # Preview Container Box
        self.preview_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.preview_box.get_style_context().add_class("preview-container")
        preview_card.pack_start(self.preview_box, True, True, 0)

        # 1. Simulated Window Headerbar
        self.preview_headerbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.preview_headerbar.get_style_context().add_class("preview-headerbar")
        self.header_title = Gtk.Label(label="📁 File Explorer (Window Headerbar)")
        self.header_btns = Gtk.Label(label="─  ◻  ✕")
        self.preview_headerbar.pack_start(self.header_title, False, False, 0)
        self.preview_headerbar.pack_end(self.header_btns, False, False, 0)
        self.preview_box.pack_start(self.preview_headerbar, False, False, 0)

        # 2. Simulated Start Menu
        self.preview_menu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.preview_menu.get_style_context().add_class("preview-menu")
        menu_lbl = Gtk.Label(label="🔍 Type here to search (Start Menu Card)")
        menu_lbl.set_xalign(0)
        menu_apps = Gtk.Label(label="🌐 Browser   ⚙️ Settings   💻 Terminal   📁 Files")
        menu_apps.set_xalign(0)
        self.preview_menu.pack_start(menu_lbl, False, False, 0)
        self.preview_menu.pack_start(menu_apps, False, False, 0)
        self.preview_box.pack_start(self.preview_menu, False, False, 0)

        # 3. Simulated Compact Applet Popup (Sound/Network)
        self.preview_popup = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.preview_popup.get_style_context().add_class("preview-popup")
        popup_header = Gtk.Label(label="Quick Settings / Network Popup (Compact)")
        popup_header.set_markup("<span color='#60cdff' size='small'><b>Quick Settings / Network Popup (Compact)</b></span>")
        popup_header.set_xalign(0)
        popup_item1 = Gtk.Label(label="📶 Wi-Fi: Connected (5GHz)")
        popup_item1.set_xalign(0)
        popup_item2 = Gtk.Label(label="🔊 Volume: 80%")
        popup_item2.set_xalign(0)
        self.preview_popup.pack_start(popup_header, False, False, 0)
        self.preview_popup.pack_start(popup_item1, False, False, 0)
        self.preview_popup.pack_start(popup_item2, False, False, 0)
        self.preview_box.pack_start(self.preview_popup, False, False, 0)

        # 4. Simulated Taskbar at bottom
        self.preview_taskbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.preview_taskbar.get_style_context().add_class("preview-taskbar")
        tb_weather = Gtk.Label(label="🌤️ 24°C Sunny")
        tb_center = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        tb_start = Gtk.Label(label="🪟")
        tb_app1 = Gtk.Label(label="📁")
        tb_app1.get_style_context().add_class("taskbar-active-btn")
        tb_app2 = Gtk.Label(label="🌐")
        tb_app3 = Gtk.Label(label="💻")
        tb_center.pack_start(tb_start, False, False, 0)
        tb_center.pack_start(tb_app1, False, False, 0)
        tb_center.pack_start(tb_app2, False, False, 0)
        tb_center.pack_start(tb_app3, False, False, 0)

        tb_tray = Gtk.Label(label="🔊  📶  🔋 98%  |  11:47 AM")

        self.preview_taskbar.pack_start(tb_weather, False, False, 0)
        self.preview_taskbar.set_center_widget(tb_center)
        self.preview_taskbar.pack_end(tb_tray, False, False, 0)
        self.preview_box.pack_end(self.preview_taskbar, False, False, 0)

        # Action Buttons Box
        action_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        right_vbox.pack_end(action_vbox, False, False, 0)

        self.status_label = Gtk.Label(label="Ready to customize and apply Windows 11 theme.")
        self.status_label.set_xalign(0.5)
        action_vbox.pack_start(self.status_label, False, False, 0)

        self.btn_apply = Gtk.Button(label="Apply Windows 11 Acrylic Theme")
        self.btn_apply.get_style_context().add_class("btn-primary")
        self.btn_apply.connect("clicked", self.on_apply_clicked)
        action_vbox.pack_start(self.btn_apply, False, False, 0)

        self.btn_restore = Gtk.Button(label="Restore Default Mint Desktop Theme")
        self.btn_restore.get_style_context().add_class("btn-secondary")
        self.btn_restore.connect("clicked", self.on_restore_clicked)
        action_vbox.pack_start(self.btn_restore, False, False, 0)

        self.on_preview_update()

    def create_layer_row(self, container, label_text, default_state, callback, is_master=False):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        row.get_style_context().add_class("layer-row-master" if is_master else "layer-row")
        lbl = Gtk.Label(label=label_text)
        lbl.set_xalign(0)
        sw = Gtk.Switch()
        sw.set_active(default_state)
        sw.connect("state-set", lambda w, s: (callback(), False)[1])
        row.pack_start(lbl, True, True, 0)
        row.pack_end(sw, False, False, 0)
        container.pack_start(row, False, False, 0)
        return sw

    def create_sub_row(self, container, label_text, default_state, callback):
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        lbl = Gtk.Label(label=label_text)
        lbl.set_xalign(0)
        sw = Gtk.Switch()
        sw.set_active(default_state)
        sw.connect("state-set", lambda w, s: (callback(), False)[1])
        row.pack_start(lbl, True, True, 0)
        row.pack_end(sw, False, False, 0)
        container.pack_start(row, False, False, 0)
        return sw

    def on_wallpaper_changed(self, combo):
        active_id = combo.get_active_id()
        if active_id:
            self.selected_wallpaper = active_id
            name = combo.get_active_text()
            self.wp_label.set_markup(f"<span color='#60cdff'><b>{name}</b></span>")
            self.on_preview_update()

    def on_slider_blur_changed(self, scale):
        val = int(scale.get_value())
        self.blur_val_lbl.set_text(f"{val}px")
        self.on_preview_update()

    def on_slider_tint_changed(self, scale):
        val = int(scale.get_value())
        self.tint_val_lbl.set_text(f"{val}%")
        self.on_preview_update()

    def on_layer2_master_toggled(self):
        master_active = self.sw_layer2_master.get_active()
        self.sub_blur_box.set_sensitive(master_active)
        self.on_preview_update()

    def on_preview_update(self, *args):
        master_blur = self.sw_layer2_master.get_active()
        opacity = self.scale_tint.get_value() / 100.0

        # Update simulated preview components
        def apply_style(widget, blur_active, base_rgba):
            r, g, b = base_rgba
            alpha = opacity if blur_active else 0.95
            bg_css = f"background-color: rgba({r}, {g}, {b}, {alpha});"
            provider = Gtk.CssProvider()
            provider.load_from_data(f"box {{ {bg_css} }}".encode())
            widget.get_style_context().add_provider(provider, Gtk.STYLE_PROVIDER_PRIORITY_USER)

        apply_style(self.preview_taskbar, master_blur and self.sw_blur_taskbar.get_active(), (20, 20, 26))
        apply_style(self.preview_headerbar, master_blur and self.sw_blur_windows.get_active(), (30, 30, 38))
        apply_style(self.preview_menu, master_blur and self.sw_blur_menu.get_active(), (22, 22, 28))
        apply_style(self.preview_popup, master_blur and self.sw_blur_popups.get_active(), (22, 22, 28))

    def on_apply_clicked(self, btn):
        self.btn_apply.set_sensitive(False)
        self.status_label.set_markup("<span color='#60cdff'><b>Applying Windows 11 theme to Cinnamon Desktop...</b></span>")

        master_blur = self.sw_layer2_master.get_active()
        wallpaper = self.selected_wallpaper
        slideshow = self.sw_slideshow.get_active()
        blur_taskbar = master_blur and self.sw_blur_taskbar.get_active()
        blur_menu = master_blur and self.sw_blur_menu.get_active()
        blur_popups = master_blur and self.sw_blur_popups.get_active()
        blur_windows = master_blur and self.sw_blur_windows.get_active()
        blur_radius = int(self.scale_blur.get_value())
        tint_opacity = int(self.scale_tint.get_value())

        def do_install():
            success, logs = perform_theme_install(
                mode="dark", wallpaper=wallpaper, slideshow=slideshow,
                blur_taskbar=blur_taskbar, blur_menu=blur_menu, blur_popups=blur_popups,
                blur_windows=blur_windows, blur_radius=blur_radius, tint_opacity=tint_opacity
            )
            GLib.idle_add(self.on_install_finished, success)

        import threading
        t = threading.Thread(target=do_install, daemon=True)
        t.start()

    def on_install_finished(self, success):
        self.btn_apply.set_sensitive(True)
        if success:
            self.status_label.set_markup("<span color='#2ecc71'><b>✓ Windows 11 Acrylic Theme successfully applied!</b></span>")
        else:
            self.status_label.set_markup("<span color='#e74c3c'><b>Error applying theme. Check terminal logs.</b></span>")

    def on_restore_clicked(self, btn):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Restore Default Theme"
        )
        dialog.format_secondary_text("Are you sure you want to restore default Mint desktop theme?")
        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.btn_restore.set_sensitive(False)
            self.status_label.set_markup("<span color='#60cdff'><b>Restoring default Mint desktop theme...</b></span>")
            success, logs = perform_restore_defaults()
            self.btn_restore.set_sensitive(True)
            if success:
                self.status_label.set_markup("<span color='#2ecc71'><b>✓ Restored default desktop theme.</b></span>")
            else:
                self.status_label.set_markup("<span color='#e74c3c'><b>Error restoring defaults.</b></span>")

def main():
    parser = argparse.ArgumentParser(description="Windows 11 Theme Customizer (Pure Native GTK)")
    parser.add_argument("--cli", action="store_true", help="Silent CLI install without GUI")
    parser.add_argument("--light", action="store_true", help="Apply light mode")
    parser.add_argument("--restore", action="store_true", help="Restore default Mint desktop theme")
    args, unknown = parser.parse_known_args()

    if args.restore:
        perform_restore_defaults()
        sys.exit(0)

    if args.cli:
        mode = "light" if args.light else "dark"
        perform_theme_install(mode=mode)
        sys.exit(0)

    app = Win11CustomizerWindow()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
