#!/bin/sh
# Local Blood compatibility shim. Only redirect the cases tested below.
# Decide before reading stdin or running a child. Never replay a command.
tool=${0##*/}
bindir=${0%/*}/../bin
case "$tool" in
    sed) blood=$bindir/bsed ;;
    sort) blood=$bindir/bsort ;;
    wc) blood=$bindir/bwc ;;
    diff) blood=$bindir/bdiff ;;
    bat) blood=$bindir/bbat ;;
    sd) blood=$bindir/blood-sd ;;
    fzf) blood=$bindir/bfzf ;;
    tokei) blood=$bindir/blood-loc ;;
    ps) blood=$bindir/bpm ;;
    hyperfine) blood=$bindir/bbench ;;
    *) exit 127 ;;
esac
original() {
    rest=${PATH-}:
    while [ -n "$rest" ]; do
        dir=${rest%%:*}
        rest=${rest#*:}
        candidate=${dir:-.}/$tool
        [ -f "$candidate" ] || continue
        [ -x "$candidate" ] || continue
        # Same-file checks also catch symlinks and repeated PATH entries on Linux.
        # shellcheck disable=SC3013
        [ "$candidate" -ef "$0" ] && continue
        # A previous Blood release may precede the original on PATH.
        if /usr/bin/head -c 128 -- "$candidate" | /usr/bin/grep -aq '^# Local Blood compatibility shim'; then
            continue
        fi
        # A successful exec always ends the search.
        # shellcheck disable=SC2093
        exec "$candidate" "$@"
    done
    printf '%s: original command unavailable on PATH\n' "$tool" >&2
    exit 127
}
if [ "${BLOOD_SHIM_OFF:-0}" = 1 ] || [ ! -f "$blood" ] || [ ! -x "$blood" ]; then
    original "$@"
fi
case "$tool" in
    sed)
        # Plain non-mutating line selections, with one optional regular file.
        case $# in
            2) ;;
            3) case $3 in -*) original "$@" ;; esac
               [ -f "$3" ] || original "$@" ;;
            *) original "$@" ;;
        esac
        [ "$1" = -n ] || original "$@"
        case $2 in *p) range=${2%p} ;; *) original "$@" ;; esac
        start=${range%%,*}
        end=${range#*,}
        case $start in ''|0*|*[!0-9]*) original "$@" ;; esac
        case $end in '$') ;; ''|0*|*[!0-9]*) original "$@" ;; esac
        exec "$blood" "$@"
        ;;
    sort)
        case ${LC_ALL:-${LC_COLLATE:-${LANG:-C}}} in
            C|C.UTF-8|C.utf8|POSIX) ;;
            *) original "$@" ;;
        esac
        for arg do
            case $arg in
                -|-r|-u|-ru|-ur|--unique|--reverse) ;;
                -*) original "$@" ;;
                *) [ -f "$arg" ] || original "$@" ;;
            esac
        done
        exec "$blood" "$@"
        ;;
    wc)
        # Newline and byte counts avoid locale-dependent word segmentation.
        counts=0
        for arg do
            case $arg in
                -l|-c|-lc|-cl|--lines|--bytes) counts=1 ;;
                -) ;;
                -*) original "$@" ;;
                *) [ -f "$arg" ] || original "$@" ;;
            esac
        done
        [ "$counts" = 1 ] || original "$@"
        exec "$blood" "$@"
        ;;
    diff)
        case $# in
            2) left=$1 right=$2 ;;
            3) case $1 in -u|-q|--brief) ;; *) original "$@" ;; esac
               left=$2 right=$3 ;;
            *) original "$@" ;;
        esac
        for arg in "$left" "$right"; do
            case $arg in -*) original "$@" ;; esac
            [ -f "$arg" ] || original "$@"
        done
        exec "$blood" "$@"
        ;;
    bat)
        [ -z "${BAT_CONFIG_PATH-}${BAT_OPTS-}${BAT_STYLE-}${BAT_PAGER-}${BAT_THEME-}" ] || original "$@"
        [ ! -f "${XDG_CONFIG_HOME:-$HOME/.config}/bat/config" ] || original "$@"
        for arg do
            case $arg in
                -|-p|-pp|--plain|--color=never|--paging=never) ;;
                -*) original "$@" ;;
                *) [ -f "$arg" ] || original "$@" ;;
            esac
        done
        exec "$blood" "$@"
        ;;
    sd)
        # Literal stdin work only. sd rewrites file operands in place.
        [ ! -t 0 ] || original "$@"
        case $# in
            2) case $1 in ''|-*|*[!a-zA-Z0-9_]*) original "$@" ;; esac
               case $2 in -*|*[!a-zA-Z0-9_]*) original "$@" ;; esac ;;
            3) case $1 in -F|--fixed-strings) ;; *) original "$@" ;; esac
               case $2 in ''|-*) original "$@" ;; esac
               case $3 in -*) original "$@" ;; esac ;;
            *) original "$@" ;;
        esac
        exec "$blood" "$@"
        ;;
    fzf)
        # Keep interactive selection and ranked output in fzf.
        [ ! -t 0 ] || original "$@"
        [ -z "${FZF_DEFAULT_OPTS_FILE-}" ] || original "$@"
        case ${FZF_DEFAULT_OPTS-} in
            ''|'--height 40% --border --inline-info') ;;
            *) original "$@" ;;
        esac
        compatible() {
            no_sort=0
            filter=0
            while [ "$#" -gt 0 ]; do
                case $1 in
                    --no-sort) no_sort=1 ;;
                    --exact) ;;
                    -f|--filter) shift; [ "$#" -gt 0 ] || return 1; query=$1; filter=$((filter+1)) ;;
                    --filter=*) query=${1#*=}; filter=$((filter+1)) ;;
                    *) return 1 ;;
                esac
                shift
            done
            [ "$no_sort" = 1 ] && [ "$filter" = 1 ] || return 1
            case $query in ''|-*|*[!a-zA-Z0-9_.-]*) return 1 ;; esac
        }
        compatible "$@" || original "$@"
        exec "$blood" "$@"
        ;;
    tokei)
        # Human summary only. Keep tokei's export formats and settings.
        for config in .tokeirc tokei.toml .tokei.toml "$HOME/.tokeirc" "${XDG_CONFIG_HOME:-$HOME/.config}/tokei.toml"; do
            [ ! -f "$config" ] || original "$@"
        done
        for arg do
            case $arg in -*) original "$@" ;; esac
            [ -e "$arg" ] || original "$@"
        done
        exec "$blood" "$@"
        ;;
    ps)
        # Only an interactive all-process snapshot. Scripts need procps columns.
        [ -t 1 ] || original "$@"
        [ "$#" -eq 1 ] || original "$@"
        [ "$1" = aux ] || original "$@"
        [ -z "${PS_FORMAT-}${PS_PERSONALITY-}" ] || original "$@"
        exec "$blood" --once --kernel
        ;;
    hyperfine)
        # Only explicit run counts and a human report. Never add parity executions.
        compatible() {
            runs='' warmup='' commands=0
            while [ "$#" -gt 0 ]; do
                case $1 in
                    -r|--runs) [ -z "$runs" ] && [ "$#" -ge 2 ] || return 1
                        runs=$2; shift
                        case $runs in ''|0*|*[!0-9]*) return 1 ;; esac ;;
                    -w|--warmup) [ -z "$warmup" ] && [ "$#" -ge 2 ] || return 1
                        warmup=$2; shift
                        case $warmup in ''|*[!0-9]*) return 1 ;; esac ;;
                    -*|'') return 1 ;;
                    *) commands=$((commands+1)) ;;
                esac
                shift
            done
            [ -n "$runs" ] && [ "$commands" -ge 1 ]
        }
        compatible "$@" || original "$@"
        if [ -z "$warmup" ]; then set -- -w 0 "$@"; fi
        exec "$blood" --no-verify --order sequential --shell sh "$@"
        ;;
esac
