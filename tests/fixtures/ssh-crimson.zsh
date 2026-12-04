# KALI CRIMSON OPERATIONS
# Custom SSH Experience
# ==========================================

if [[ -n "$SSH_CONNECTION" ]]; then

    PROMPT='
%F{red}╭─ %B KALI%b%f %F{242}//%f %F{white}%n@%m%f %F{242}─%f %F{white}%~%f
%F{red}╰─❯%f '

    RPROMPT='%(?..%F{red}EXIT:%?%f )%F{242}SSH · %D{%H:%M:%S}%f'

    if (( EUID == 0 )); then
        PROMPT='
%F{red}%B╭─ ROOT ACCESS // %n@%m%b%f %F{white}%~%f
%F{red}╰─#%f '
    fi

fi


# CRIMSON OPERATIONS - SSH Banner
if [[ -o interactive && -n "$SSH_CONNECTION" && -z "$CRIMSON_BANNER_SHOWN" ]]; then
    export CRIMSON_BANNER_SHOWN=1

    if command -v fastfetch >/dev/null 2>&1; then
        fastfetch --config "${${(%):-%x}:A:h}/fastfetch/crimson.jsonc"
    fi

    printf '\033[32m[+] SSH SESSION ESTABLISHED\033[0m\n\n'
fi
