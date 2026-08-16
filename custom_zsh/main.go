package main

import (
	"flag"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"
)

var (
	homeDir        string
	ohMyZshDir     string
	customThemeDir string
	customPluginDir string
	zshrcPath      string
)

func init() {
	var err error
	homeDir, err = os.UserHomeDir()
	if err != nil {
		fmt.Printf(" [!] Error getting user home directory: %v\n", err)
		os.Exit(1)
	}

	ohMyZshDir = filepath.Join(homeDir, ".oh-my-zsh")
	customThemeDir = filepath.Join(ohMyZshDir, "custom", "themes")
	customPluginDir = filepath.Join(ohMyZshDir, "custom", "plugins")
	zshrcPath = filepath.Join(homeDir, ".zshrc")
}

func main() {
	setDefault := flag.Bool("default", true, "Set Zsh as the default user login shell")
	uninstall := flag.Bool("uninstall", false, "Uninstall custom Windows 11 Zsh configuration")
	flag.Parse()

	fmt.Println("==================================================================")
	fmt.Println("  🪟 Windows 11 Acrylic & Fluent Zsh Setup (Oh My Zsh Engine)     ")
	fmt.Println("==================================================================")

	if *uninstall {
		doUninstall()
		return
	}

	doInstall(*setDefault)
}

func doInstall(setDefault bool) {
	// 1. Check prerequisites
	checkPrerequisites()

	// 2. Install Oh My Zsh if missing
	installOhMyZsh()

	// 3. Install Plugins
	installPlugin("zsh-autosuggestions", "https://github.com/zsh-users/zsh-autosuggestions.git")
	installPlugin("zsh-syntax-highlighting", "https://github.com/zsh-users/zsh-syntax-highlighting.git")

	// 4. Install Windows 11 Custom Theme
	installTheme()

	// 5. Configure .zshrc
	configureZshrc()

	// 6. Set default shell if requested
	if setDefault {
		setDefaultShell()
	}

	fmt.Println("\n [✓] Windows 11 Zsh Theme & Configuration successfully installed!")
	fmt.Println("  👉 To launch and enjoy your new shell, simply run:")
	fmt.Println("     zsh")
	fmt.Println("==================================================================")
}

func checkPrerequisites() {
	fmt.Println("[*] Checking system dependencies...")
	deps := []string{"zsh", "git", "curl"}
	for _, dep := range deps {
		_, err := exec.LookPath(dep)
		if err != nil {
			fmt.Printf(" [!] Missing required tool '%s'. Please install it first.\n", dep)
			os.Exit(1)
		}
		fmt.Printf("  [+] Found '%s'\n", dep)
	}
}

func installOhMyZsh() {
	if _, err := os.Stat(ohMyZshDir); err == nil {
		fmt.Println(" [+] Oh My Zsh is already installed.")
		return
	}

	fmt.Println("[*] Installing Oh My Zsh (unattended mode)...")
	cmdStr := `sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended`
	cmd := exec.Command("bash", "-c", cmdStr)
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	if err := cmd.Run(); err != nil {
		fmt.Printf(" [!] Failed to install Oh My Zsh: %v\n", err)
		os.Exit(1)
	}
	fmt.Println(" [+] Oh My Zsh installed successfully.")
}

func installPlugin(name, repoURL string) {
	dest := filepath.Join(customPluginDir, name)
	if _, err := os.Stat(dest); err == nil {
		fmt.Printf(" [+] Plugin '%s' already installed.\n", name)
		return
	}

	fmt.Printf("[*] Installing plugin '%s'...\n", name)
	os.MkdirAll(customPluginDir, 0755)
	cmd := exec.Command("git", "clone", "--depth=1", repoURL, dest)
	if err := cmd.Run(); err != nil {
		fmt.Printf(" [!] Failed to clone plugin '%s': %v\n", name, err)
		return
	}
	fmt.Printf(" [+] Plugin '%s' installed.\n", name)
}

func installTheme() {
	fmt.Println("[*] Deploying Windows 11 Fluent Zsh Theme...")
	os.MkdirAll(customThemeDir, 0755)

	exePath, _ := os.Executable()
	srcThemeDir := filepath.Dir(exePath)

	// Look in local custom_zsh/themes
	candidates := []string{
		filepath.Join(srcThemeDir, "themes", "windows11.zsh-theme"),
		filepath.Join(srcThemeDir, "..", "custom_zsh", "themes", "windows11.zsh-theme"),
		"themes/windows11.zsh-theme",
		"custom_zsh/themes/windows11.zsh-theme",
	}

	var themeSrc string
	for _, c := range candidates {
		if _, err := os.Stat(c); err == nil {
			themeSrc = c
			break
		}
	}

	if themeSrc == "" {
		// Fallback embedded theme
		themeSrc = filepath.Join(customThemeDir, "windows11.zsh-theme")
		writeEmbeddedTheme(themeSrc)
	} else {
		destFile := filepath.Join(customThemeDir, "windows11.zsh-theme")
		copyFile(themeSrc, destFile)
	}

	fmt.Println(" [+] Theme installed to ~/.oh-my-zsh/custom/themes/windows11.zsh-theme")
}

func writeEmbeddedTheme(dest string) {
	content := `# Windows 11 Acrylic & Fluent Dark Theme for Oh My Zsh
export VIRTUAL_ENV_DISABLE_PROMPT=1
ZSH_THEME_GIT_PROMPT_PREFIX=" %{$fg_bold[blue]%} %{$fg[cyan]%}"
ZSH_THEME_GIT_PROMPT_SUFFIX="%{$reset_color%}"
ZSH_THEME_GIT_PROMPT_DIRTY=" %{$fg[yellow]%}●"
ZSH_THEME_GIT_PROMPT_CLEAN=" %{$fg[green]%}✔"

function win11_virtualenv_info() {
    if [[ -n "$VIRTUAL_ENV" ]]; then
        echo "%{$fg_bold[green]%}🐍 ($(basename $VIRTUAL_ENV))%{$reset_color%} "
    elif [[ -n "$CONDA_DEFAULT_ENV" ]]; then
        echo "%{$fg_bold[green]%}🐍 ($CONDA_DEFAULT_ENV)%{$reset_color%} "
    fi
}

PROMPT='%{$fg_bold[cyan]%}%n%{$fg[white]%}@%{$fg[magenta]%}%m 📁 %{$fg_bold[yellow]%}%~%{$reset_color%}$(git_prompt_info) %{$fg_bold[cyan]%}➜%{$reset_color%} '
RPROMPT='$(win11_virtualenv_info)%(?..%{$fg_bold[red]%}[%?]%{$reset_color%} )%{$fg[blue]%}%T%{$reset_color%}'
`
	os.WriteFile(dest, []byte(content), 0644)
}

func configureZshrc() {
	fmt.Println("[*] Configuring ~/.zshrc...")

	// Backup existing .zshrc
	if _, err := os.Stat(zshrcPath); err == nil {
		bak := fmt.Sprintf("%s.bak.%d", zshrcPath, time.Now().Unix())
		copyFile(zshrcPath, bak)
		fmt.Printf(" [+] Backed up existing .zshrc to %s\n", bak)
	}

	exePath, _ := os.Executable()
	srcDir := filepath.Dir(exePath)
	candidates := []string{
		filepath.Join(srcDir, "template.zshrc"),
		filepath.Join(srcDir, "..", "custom_zsh", "template.zshrc"),
		"template.zshrc",
		"custom_zsh/template.zshrc",
	}

	var zshrcSrc string
	for _, c := range candidates {
		if _, err := os.Stat(c); err == nil {
			zshrcSrc = c
			break
		}
	}

	if zshrcSrc != "" {
		copyFile(zshrcSrc, zshrcPath)
	} else {
		// Default config
		content := `# Path to your oh-my-zsh installation.
export ZSH="$HOME/.oh-my-zsh"
ZSH_THEME="windows11"
plugins=(git zsh-autosuggestions zsh-syntax-highlighting sudo history colored-man-pages)
source $ZSH/oh-my-zsh.sh

export LANG=en_US.UTF-8
alias ll='ls -la --color=auto'
alias la='ls -A --color=auto'
alias cls='clear'
alias dir='ls -la'
alias ..='cd ..'
alias update='sudo apt update && sudo apt upgrade -y'
alias theme='python3 /home/javad/Projects/debianThemes/install.py'
`
		os.WriteFile(zshrcPath, []byte(content), 0644)
	}

	fmt.Println(" [+] ~/.zshrc configured with plugins & Windows 11 theme.")
}

func setDefaultShell() {
	zshPath, err := exec.LookPath("zsh")
	if err != nil {
		return
	}
	fmt.Printf("[*] Setting default shell to %s...\n", zshPath)
	cmd := exec.Command("chsh", "-s", zshPath)
	cmd.Stdin = os.Stdin
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	cmd.Run()

	// Also configure GNOME Terminal default profile
	profCmd := exec.Command("gsettings", "get", "org.gnome.Terminal.ProfilesList", "default")
	out, err := profCmd.Output()
	if err == nil {
		profID := strings.Trim(strings.TrimSpace(string(out)), "'")
		if profID != "" {
			schema := fmt.Sprintf("org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:%s/", profID)
			exec.Command("gsettings", "set", schema, "use-custom-command", "true").Run()
			exec.Command("gsettings", "set", schema, "custom-command", zshPath).Run()
		}
	}
}

func doUninstall() {
	fmt.Println("[*] Uninstalling Windows 11 Zsh theme...")
	themePath := filepath.Join(customThemeDir, "windows11.zsh-theme")
	os.Remove(themePath)

	// Look for latest backup
	files, _ := filepath.Glob(filepath.Join(homeDir, ".zshrc.bak.*"))
	if len(files) > 0 {
		latestBak := files[len(files)-1]
		copyFile(latestBak, zshrcPath)
		fmt.Printf(" [+] Restored ~/.zshrc from %s\n", latestBak)
	}
	fmt.Println(" [✓] Uninstalled successfully.")
}

func copyFile(src, dst string) error {
	in, err := os.Open(src)
	if err != nil {
		return err
	}
	defer in.Close()

	out, err := os.Create(dst)
	if err != nil {
		return err
	}
	defer out.Close()

	_, err = io.Copy(out, in)
	return err
}
