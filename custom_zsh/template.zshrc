# Path to your oh-my-zsh installation.
export ZSH="$HOME/.oh-my-zsh"

# Set theme to windows11
ZSH_THEME="windows11"

# Standard Oh My Zsh settings
CASE_SENSITIVE="false"
HYPHEN_INSENSITIVE="true"
zstyle ':omz:update' mode reminder
DISABLE_AUTO_TITLE="true"
ENABLE_CORRECTION="false"
COMPLETION_WAITING_DOTS="true"

# Plugins
plugins=(
    git
    zsh-autosuggestions
    zsh-syntax-highlighting
    sudo
    history
    colored-man-pages
)

# Load Oh My Zsh
source $ZSH/oh-my-zsh.sh

# User configuration & Environment
export LANG=en_US.UTF-8
export EDITOR='nano'

# Useful Aliases matching Windows 11 & Linux convenience
alias ll='ls -la --color=auto'
alias la='ls -A --color=auto'
alias l='ls -CF --color=auto'
alias cls='clear'
alias dir='ls -la'
alias ..='cd ..'
alias ...='cd ../..'
alias update='sudo apt update && sudo apt upgrade -y'
alias theme='python3 /home/javad/Projects/debianThemes/install.py'

# Custom high-contrast syntax highlighting for Acrylic dark background
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=#777777,bold"
