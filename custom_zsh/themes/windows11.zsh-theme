# Windows 11 Acrylic & Fluent Dark Theme for Oh My Zsh
# Colors: Blue: #0078d4, Cyan: #60cdff, Magenta: #9b59b6, Green: #2ecc71, Yellow: #f1c40f, Red: #e74c3c

# Disable virtualenv default prompt prefix so we can style it in RPROMPT
export VIRTUAL_ENV_DISABLE_PROMPT=1

# Format git info
ZSH_THEME_GIT_PROMPT_PREFIX=" %{$fg_bold[blue]%} %{$fg[cyan]%}"
ZSH_THEME_GIT_PROMPT_SUFFIX="%{$reset_color%}"
ZSH_THEME_GIT_PROMPT_DIRTY=" %{$fg[yellow]%}●"
ZSH_THEME_GIT_PROMPT_CLEAN=" %{$fg[green]%}✔"

# Virtualenv / Conda Environment Indicator
function win11_virtualenv_info() {
    if [[ -n "$VIRTUAL_ENV" ]]; then
        echo "%{$fg_bold[green]%}🐍 ($(basename $VIRTUAL_ENV))%{$reset_color%} "
    elif [[ -n "$CONDA_DEFAULT_ENV" ]]; then
        echo "%{$fg_bold[green]%}🐍 ($CONDA_DEFAULT_ENV)%{$reset_color%} "
    fi
}

# Single-line Clean Windows 11 Prompt with Folder Icon
PROMPT='%{$fg_bold[cyan]%}%n%{$fg[white]%}@%{$fg[magenta]%}%m 📁 %{$fg_bold[yellow]%}%~%{$reset_color%}$(git_prompt_info) %{$fg_bold[cyan]%}➜%{$reset_color%} '

# Right Prompt with Python VirtualEnv, Error Codes & Timestamp
RPROMPT='$(win11_virtualenv_info)%(?..%{$fg_bold[red]%}[%?]%{$reset_color%} )%{$fg[blue]%}%T%{$reset_color%}'
