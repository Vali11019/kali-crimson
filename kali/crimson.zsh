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

    PROMPT='%F{#FF5555}%n@%m%f %F{#555555}::%f %F{#E6E6E6}%~%f
%F{#DC143C}❯%0(#.#.❯)%f '

    RPROMPT='%(?..%F{#FF5555}EXIT:%?%f )%F{#FF5555}● '"$CRIMSON_SESSION"'%f %F{#8B949E}%D{%H:%M:%S}%f'

    if [[ -z "$CRIMSON_BANNER_SHOWN" ]]; then
        export CRIMSON_BANNER_SHOWN=1

        if command -v fastfetch >/dev/null 2>&1; then
            fastfetch --config "${${(%):-%x}:A:h}/fastfetch/crimson.jsonc"
        fi

        printf '\033[32m[+] %s\033[0m\n\n' "$CRIMSON_STATUS"
    fi

fi
