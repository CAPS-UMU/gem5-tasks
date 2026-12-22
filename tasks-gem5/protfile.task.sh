
declare_task "profile" "Profile gem5. Options:
        report: Directory of run with a report to profile (will select the latest report by default), or path to a specific report
        --binary: Path of the binary that was used to generate the report
        --base: Base profile for comparing
"


profile_run() {
    local report="$1"
    local binary="$2"
    local base="$3"

    pushd "$GEM5_ROOT" > /dev/null

    if [[ -f "$report" ]] ; then
        local latest_report="$report"
    elif [[ -d "$report" ]] ; then
        # About nullglob/dotglob: https://mywiki.wooledge.org/BashFAQ/004
        shopt -s nullglob dotglob
        local cpu_reports=($report/cpu-profile*)
        local heap_reports=($report/heap-profile/*)
        if ! (( ${#cpu_reports[*]} )) && ! (( ${#heap_reports[*]} )); then
            echo "No reports found in $report, please use --cpu-profile or --heap-profile when running ./simulate" >&2
            exit 1
        fi
        shopt -u nullglob dotglob

        local latest_report=""
        for file in "${cpu_reports[@]}" "${heap_reports[@]}"; do
            if [[ -z "$latest_report" ]] || [[ "$file" -nt "$latest_report" ]] ; then
                latest_report="$file"
            fi
        done
    else
        echo "Error: $report is a valid path" >&2
        exit 1
    fi

    if [[ -z "$binary" ]] ; then
        # You usually profile CPU time with the opt_pprof binary, and heap
        # usage with opt
        if [[ "$latest_report" == "$report"/cpu-profile* ]]; then
            local build_type="opt_pprof"
        else
            local build_type="opt"
        fi
        binary="${GEM5_ROOT}/$(get_gem5_binary "${ENABLED_ARCHITECTURES[0]}" "${ENABLED_PROTOCOLS[0]}" "$build_type")"
    fi
    # echo "Will read symbols from $binary"

    # echo "Generating profile for $latest_report, this will take a while"

    pprof_args=(-http=localhost:8080 -no_browser "$binary" "$latest_report")
    if [[ -n "$base" ]] ; then
        pprof_args=("--base=$base" "${pprof_args[@]}")
        # echo "Base profile is $base"
    fi
    pprof_cmd=(pprof "${pprof_args[@]}")
    if [[ -n "$APPTAINER_SANDBOX" ]] ; then
        pprof_cmd=(apptainer exec "$(absolute_path "$APPTAINER_SANDBOX")" "${pprof_cmd[@]}")
    fi

    echo "Running ${pprof_cmd[@]}"
    "${pprof_cmd[@]}"

    popd > /dev/null
}

task_profile() {
    local report=""
    local binary=""
    local base=""

    local options
    options="$(simpler_getopt "binary:,base:" "$@")"
    eval set -- "$options"

    while [[ $# -gt 0 ]]; do
        case "$1" in
            --binary)
                binary="$2"
                shift 2
                ;;
            --base)
                base="$2"
                shift 2
                ;;
            --)
                shift
                break
                ;;
            *)
                echo "Unknown argument: $1" >&2
                exit 1
                ;;
        esac
    done

    if [[ $# -gt 0 ]]; then
        report="$1"
        shift
    fi

    if [[ $# -gt 0 ]]; then
        echo "Unknown argument: $1" >&2
        exit 1
    fi

    if [[ -z "$report" ]]; then
        echo "Error: run-dir argument is required" >&2
        exit 1
    fi

    profile_run "$report" "$binary" "$base"
}
