# 🎨 Windows 11 Acrylic & Fluent Desktop Suite for Linux Mint

> A modern, ultra-sleek, and cohesive desktop experience crafted for the **Cinnamon Desktop Environment** (tested on **Linux Mint 22.3 Zena / Cinnamon 6.6+**).

![Windows 11 Acrylic Desktop Theme](win.png)

---

## ✨ Overview

Bring the refined, modern aesthetics of **Windows 11 Fluent & Acrylic Design** to your Linux desktop. This customization suite is built from the ground up to deliver a seamless, high-performance experience with attention to every visual detail:

- **💎 Neutral Translucent Glass (Acrylic & Mica):** Sophisticated translucent materials across window titlebars, headerbars, taskbars, context menus, and the Start menu with subtle specular highlight borders and inner glow.
- **🪟 Modern Window Ergonomics:** Smooth 12px rounded window corners with native GTK 3, GTK 4, and Metacity support. Seamlessly adapts across normal, maximized, and tiled states.
- **📂 Official Ultra-HD Fluent Icon Pack:** Authentic warm yellow Fluent folders, specialized shell places (Desktop, Documents, Downloads, Music, Pictures, Videos, Recycle Bin), and hardware devices that stay razor-sharp at any display scaling or 4K resolution.
- **⚡ Supercharged Zsh Shell (Go Engine):** A custom single-line Fluent Zsh prompt with Git branch status, execution metrics, folder glyphs, active Python VirtualEnv indicators, autosuggestions, and syntax highlighting — managed via a standalone high-performance Go installer.
- **🎯 1-Click Installation:** Zero tedious setup. A single command handles theme installation, icon cache updating, and live desktop reloading without requiring a system reboot.

---

## 📁 Project Structure

```text
debianThemes/
├── win.png                   # Showcase preview screenshot
├── install.py                # Main Python installer and theme manager
├── Windows11/                # Complete Windows 11 Acrylic & Fluent theme package
│   ├── cinnamon/             # Cinnamon taskbar, Start menu, and applet styles
│   ├── gtk-3.0/              # GTK 3 12px rounded windows and translucent glass headerbars
│   ├── gtk-4.0/              # GTK 4 12px rounded windows and translucent glass headerbars
│   ├── metacity-1/           # Metacity window frame and rounded glass buttons
│   ├── icons.tar.xz          # Official Ultra-HD Fluent vector icons
│   ├── cursors/              # Windows 11 cursors
│   ├── wallpapers/           # Windows 11 Ultra-HD 16:9 Bloom wallpapers
│   └── index.theme
└── custom_zsh/               # Custom Oh My Zsh package with Golang installer
    ├── main.go               # Go installer and environment manager
    ├── install-zsh           # Pre-compiled standalone Go binary
    ├── template.zshrc        # Advanced .zshrc configuration
    └── themes/               # Fluent translucent theme for Zsh
```

---

## 🚀 Installation & Usage

### 1. Apply Windows 11 Acrylic Theme
```bash
python3 install.py
```

### 2. Set Up the Custom Zsh Shell (Go Engine)
Install Oh My Zsh, productivity plugins (`zsh-autosuggestions` & `zsh-syntax-highlighting`), and the custom Windows 11 prompt:
```bash
cd custom_zsh
./install-zsh
```
*Or run directly from Go source:*
```bash
go run main.go
```

### 3. Uninstall Themes
```bash
python3 install.py --uninstall
```

---

## 🎨 Design Philosophy
Every component in this suite is designed to balance visual elegance with daily productivity:
- High contrast typography for effortless legibility.
- Lightweight CSS with zero background lag or compositor stutter.
- Native desktop integration respecting Cinnamon and GTK system standards.
