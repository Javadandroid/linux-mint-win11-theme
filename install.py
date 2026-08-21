#!/usr/bin/env python3
"""
Windows 11 Acrylic Theme Customizer & Installer for Cinnamon Desktop (Linux Mint)
Pure Native GTK + Python Interface
"""
import os
import sys
import subprocess

SCRIPT_DIR = os.path.abspath(os.path.dirname(__file__))
GTK_CUSTOMIZER = os.path.join(SCRIPT_DIR, "gui", "customizer.py")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ["--help", "-h"]:
        print("Windows 11 Acrylic Theme Customizer & Installer (Native GTK)")
        print("Usage:")
        print("  ./install.py              Launch Native GTK GUI Customizer & Installer")
        print("  ./install.py --cli        Silent CLI install (Dark Mode)")
        print("  ./install.py --cli --light Silent CLI install (Light Mode)")
        print("  ./install.py --restore    Restore default Mint desktop theme")
        sys.exit(0)

    cmd = [sys.executable, GTK_CUSTOMIZER] + sys.argv[1:]
    sys.exit(subprocess.run(cmd).returncode)
