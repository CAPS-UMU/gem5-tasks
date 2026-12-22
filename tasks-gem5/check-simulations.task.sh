declare_task "check-simulations" "Check state of simulations. All simulations are assumed to be enqueued. Options:
        --results-dir DIR: directory with simulation results (default: ${GEM5_ROOT}/results)
        --renqueue: enqueue failed and cancelled simulations
        --renqueue-ckpt: enqueue failed and cancelled simulations after removing their checkpoints
        --limit N: maximum number of jobs to renqueue before exiting directly
"

check_simulations() {
    local remaining_jobs=$(squeue -u $USER -h -o"%i" | wc -l)

    local results_dir="$1"
    local renqueue="$2"
    local renqueue_ckpt="$3"
    local limit="$4"

    local simout_filename=simout.txt
    local simerr_filename=simerr.txt
    local stdout_filename=stdout
    local stderr_filename=stderr
    local detailed_time_filename=detailed-time.txt
    local init_time_filename=init_ckpt-time.txt

    local renqueue_count=0
    local running_count=0

    while IFS="" read -u 3 -r sim_script ; do
        local sim_dir
        sim_dir="$(dirname "${sim_script}")"
        local sim_simout="${sim_dir}/${simout_filename}"
        local sim_simerr="${sim_dir}/${simerr_filename}"
        local sim_stdout="${sim_dir}/${stdout_filename}"
        local sim_stderr="${sim_dir}/${stderr_filename}"
        local sim_detailed_time="${sim_dir}/${detailed_time_filename}"
        local sim_init_time="${sim_dir}/${init_time_filename}"
        local sim_status

        if grep -q "CANCELLED AT .* DUE TO TIME LIMIT" "${sim_stderr}" 2>/dev/null ; then
            sim_status="CANCELLED_timeout"
        elif grep -iq "cancelled" "${sim_stderr}" 2>/dev/null ; then
            sim_status="CANCELLED_command"
        elif [[ -f "${sim_init_time}" ]] && grep -q "terminated by signal 9" "${sim_init_time}" ; then
            sim_status="CANCELLED_oom_init"
        elif [[ -f "${sim_detailed_time}" ]] && grep -q "terminated by signal 9" "${sim_detailed_time}" ; then
            sim_status="CANCELLED_oom_detailed"
        elif [[ ! -s "${sim_stdout}" ]] ; then
            sim_status="NOSTDOUT"
        elif ! grep -q "#### Simulating from init checkpoint" "${sim_stdout}" ; then
            if ! grep -q "#### Creating init checkpoint using" "${sim_stdout}"  ; then
                sim_status="FAILED_CKPT"
            elif grep -iq "Assertion" "${sim_stdout}" ; then
                sim_status="FAILED_CKPT_Ben"
            elif grep -iq "Segmentation" "${sim_stdout}" ; then
                sim_status="FAILED_CKPT_Ben"
            elif grep -qiE 'Binary.+cannot be found' "${sim_stdout}" ; then
                sim_status="FAILED_CKPT_Ben"
            elif grep -iq "#### Simulated terminal End    ####" "${sim_stdout}" ; then
                sim_status="FAILED_CKPT_End"
            else
                sim_status="NOCKPT"
            fi
        elif grep -q "#### Failed to create init checkpoint " "${sim_stdout}" ; then
            sim_status="FAILED_CKPT"
        elif [[ ! -f "${sim_simout}" ]] ; then
            sim_status="NOSIMOUT"
        elif [[ ! -s "${sim_simout}" ]] ; then
            sim_status="EMPTY_SIMOUT"
        elif grep -q "#### Simulation completed (m5 exit)" "${sim_stdout}" ; then
            local sim_terminal
            if grep -q "ARCH_NAME=x86_64" "${sim_script}" ; then
                sim_terminal="${sim_dir}/system.pc.com_1.device"
            elif grep -q "ARCH_NAME=aarch64" "${sim_script}" ; then
                sim_terminal="${sim_dir}/system.terminal"
            elif grep -q -e "arch='\?x86_64'\?" "${sim_script}" ; then
                sim_terminal="${sim_dir}/system.pc.com_1.device"
            elif grep -q -e "arch='\?aarch64'\?" "${sim_script}" ; then
                sim_terminal="${sim_dir}/system.terminal"
            elif grep -q -e "arch='\?riscv'\?" "${sim_script}" ; then
                echo "TODO"
                sim_terminal="${sim_dir}/???"
                exit 1
            else
                echo "Cannot determine architecture in «$sim_script»"
                exit 1
            fi
            if grep -iq "Assertion" "${sim_terminal}" ; then
                sim_status="FAILED_Bench"
            elif grep -iq "Segmentation" "${sim_terminal}" ; then
                sim_status="FAILED_Bench"
            else
                sim_status="COMPLETED_Full"
            fi
        elif grep -q "#### Simulation completed (end of ROI)" "${sim_stdout}" ; then
            sim_status="COMPLETED_RoI"
        elif grep -q "#### Simulation failed" "${sim_stdout}" ; then
            sim_status="FAILED"
        else
            local firstline
            firstline="$(grep -v -E '^\gem5 Simulator System' "$sim_simout")"
            if [ -n "${firstline}" ] ; then
                if grep -q "AssertionError" "${sim_simerr}" ; then
                    sim_status="FAILED_Assert"
                elif grep "Assertion" "${sim_simerr}" | grep -q "failed." ; then
                    sim_status="FAILED_Assert"
                elif grep -qi "Error: " "${sim_simerr}" ; then
                    sim_status="FAILED_Python"
                elif grep -q "^\panic:" "${sim_simerr}" ; then
                    if grep -q "assert failure" "${sim_simerr}" ; then
                        sim_status="FAILED_Assert"
                    else
                        sim_status="FAILED_Panic"
                    fi
                elif grep -q "^Program aborted" "${sim_simerr}" ; then
                    if grep -iq "deadlock" "${sim_simerr}"; then
                        sim_status="FAILED_Deadlock"
                    else
                        sim_status="FAILED_Abort"
                    fi
                elif grep -q "gem5 has encountered a segmentation fault!" "${sim_simerr}" ; then
                    sim_status="FAILED_Segv"
                elif grep -q "fatal: " "${sim_simerr}" ; then
                   sim_status="FAILED_Fatal"
                elif grep -q "slurm_script: error" "${sim_stdout}" ; then
                    sim_status="FAILED"
                else
                    local lastline
                    lastline="$(grep -v -E '^\.+$' "$sim_simout" | tail -n1)"
                    if [[ "$lastline" =~ \.+[0-9]+ ]] ; then
                        sim_status="$(printf "R%14d" "$(echo $lastline | tr -d .)")"
                    else
                        sim_status="RUNNING"
                    fi
                fi
            else
                sim_status="RUNNING"
            fi
        fi

        if [[ "$sim_status" == *"FAILED"* || "$sim_status" == *"CANCELLED"* ]] ; then
            failed=true
        else
            failed=false
        fi

        if [[ "$sim_status" == *"COMPLETED"* ]] ; then
            completed=true
        else
            completed=false
        fi

        if ! ( $renqueue || $renqueue_ckpt ) || $failed ; then
            printf "%-15s\t%s" "${sim_status}" "${sim_dir}"
            printf "\n"
        fi

        if ( $renqueue || $renqueue_ckpt ) && $failed; then
            if $renqueue_ckpt ; then
                rm -rf "$sim_dir/ckpt"
            fi

            "$sim_dir/enqueue" </dev/null >/dev/null

            if [[ "$limit" -gt 0 ]]; then
                renqueue_count=$((renqueue_count + 1))
                if [[ "$renqueue_count" -ge "$limit" ]]; then
                    echo "Limit of ${limit} reenqueued jobs reached. Exiting."
                    exit 0
                fi
            fi
        fi

        if ! ( $failed || $completed ) ; then
            running_count=$((running_count + 1))
        fi
    done 3< <(find "${results_dir}" -name simulate -o -name simulate.sh | sort)

    if [[ "$running_count" -ne "$remaining_jobs" ]]; then
        echo "Warning: $running_count runs haven't finished but there are $remaining_jobs jobs in SLURM"
    fi
}

task_check-simulations()
{
    local results_dir="${GEM5_ROOT}/results"
    local renqueue=false
    local renqueue_ckpt=false
    local limit=-1

    while [[ $# -gt 0 ]] ; do
        if [[ "$1" == "--results-dir" ]] ; then
            shift
            [[ $# -gt 0 ]] || error_and_exit "Missing value for --results-dir"
            results_dir="$1"
        elif [[ "$1" == "--renqueue" ]] ; then
            renqueue=true
        elif [[ "$1" == "--renqueue-ckpt" ]] ; then
            renqueue_ckpt=true
        elif [[ "$1" == "--limit" ]] ; then
            shift
            [[ $# -gt 0 ]] || error_and_exit "Missing value for --limit"
            limit="$1"
        elif [[ "$1" =~ ^--results-dir=(.+)$ ]] ; then
            results_dir="${BASH_REMATCH[1]}"
        elif [[ "$1" =~ ^--limit=(.+)$ ]] ; then
            limit="${BASH_REMATCH[1]}"
        elif [[ "$1" == "--" ]] ; then
            true
        else
            error_and_exit "Unknown option '$1'"
        fi
        shift
    done

    if [[ ! -d "$results_dir" ]] ; then
        error_and_exit "«${results_dir}» is not a directory"
    fi

    check_simulations "$results_dir" "$renqueue" "$renqueue_ckpt" "$limit"
}
