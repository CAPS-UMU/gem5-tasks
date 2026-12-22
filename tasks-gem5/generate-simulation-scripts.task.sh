
declare_task "generate-simulation-scripts" "Generate simulation scripts.
"

task_generate-simulation-scripts() {
    local gen_script_py="${GEM5_ROOT}/gem5_path/scripts/run-scripts/gem5_gen_scripts.py"
    "$gen_script_py" "$@"
}

