# KALI CRIMSON OPERATIONS
# Unified SSH & Native Experience
# ==========================================

if [[ -o interactive ]]; then

    if [[ -n "$SSH_CONNECTION" || -n "$SSH_CLIENT" || -n "$SSH_TTY" ]]; then
        CRIMSON_SESSION="SSH"
        CRIMSON_STATUS="SSH SESSION ESTABLISHED"
    else
        CRIMSON_SESSION="LOCAL"
        CRIMSON_STATUS="LOCAL SESSION READY"
    fi

    PROMPT='
%F{red}╭─ %B KALI%b%f %F{242}//%f %F{white}%n@%m%f %F{242}─%f %F{white}%~%f
%F{red}╰─❯%f '

    RPROMPT='%(?..%F{red}EXIT:%?%f )%F{242}'"$CRIMSON_SESSION"' · %D{%H:%M:%S}%f'

    if (( EUID == 0 )); then
        PROMPT='
%F{red}%B╭─ ROOT ACCESS // %n@%m%b%f %F{white}%~%f
%F{red}╰─#%f '
    fi

    if [[ -z "$CRIMSON_BANNER_SHOWN" ]]; then
        export CRIMSON_BANNER_SHOWN=1

        if command -v fastfetch >/dev/null 2>&1; then
            fastfetch --config "${${(%):-%x}:A:h}/fastfetch/crimson.jsonc"
        fi

        printf '\033[32m[+] %s\033[0m\n\n' "$CRIMSON_STATUS"
    fi

fi
