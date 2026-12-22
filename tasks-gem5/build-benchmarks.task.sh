declare_task "build-benchmarks" "Build benchmarks in the host system. Options:
        --architecture X: Build only architecture X
"

# TODO: Add options to choose what benchmarks should be built.

BENCHMARKS_SPLASH3_SELECTED=(
    "apps/barnes"
    "apps/fmm"
    "apps/ocean/contiguous_partitions"
    "apps/ocean/non_contiguous_partitions"
    "apps/radiosity"
    "apps/raytrace"
    "apps/volrend"
    "apps/water-nsquared"
    "apps/water-spatial"
    "kernels/cholesky"
    "kernels/fft"
    "kernels/lu/contiguous_blocks"
    "kernels/lu/non_contiguous_blocks"
    "kernels/radix"
)

task_build-benchmarks() {
    local -a archs=("${ENABLED_ARCHITECTURES[@]}")
    options="$(simpler_getopt "architecture:" "$@")"
    eval set -- "$options"
    while [[ $# -gt 0 ]] ; do
        if [[ "--architecture" = "$1" ]] ; then
            shift
            archs=("$1")
        elif [[ "--" = "$1" ]] ; then
            true # ignore
        else
            error_and_exit "Unknown option '$1'"
        fi
        shift
    done

    for a in "${archs[@]}" ; do
        build_benchmarks "$a"
    done
}

build_m5ops() {
    local arch="$1"
    local gem5_arch="$(get_m5_arch_name ${arch})"

    echo "$(color green "Building m5ops")"
    pushd "$GEM5_ROOT/util/m5" > /dev/null
    run_in_sandbox scons -j "$(get_num_threads_for_building)" "build/$gem5_arch/out/m5"
    popd > /dev/null
}

build_benchmarks() {
    local arch="$1"

    build_m5ops "$arch"

    if [[ "$arch" = "x86_64" ]] ; then
        build_benchmarks_sumarray "$arch"
    else
        # TODO
        echo "$(color yellow "Skipping build of test benchmark (sumarray) because it is not yet supported for '$arch'. TODO: fix this")"
    fi

    if [[ "${BENCHMARKS_SPLASH3_ENABLED[$arch]}" = "yes-native" ]] ; then
        build_benchmarks_splash3 "$arch"
    elif [[ "${BENCHMARKS_SPLASH3_ENABLED[$arch]}" = "no" ]] ; then
        echo "$(color green "SPLASH3 benchmarks disabled for $arch.")"
    else
        error_and_exit "Invalid value for BENCHMARKS_SPLASH3_ENABLED[$arch] (${BENCHMARKS_SPLASH3_ENABLED[$arch]})"
    fi

    if [[ "${BENCHMARKS_PARSEC_ENABLED[$arch]}" = "yes-native" ]] ; then
        build_benchmarks_parsec "$arch"
    elif [[ "${BENCHMARKS_PARSEC_ENABLED[$arch]}" = "no" ]] ; then
        echo "$(color green "PARSEC benchmarks disabled for $arch.")"
    else
        error_and_exit "Invalid value for BENCHMARKS_PARSEC_ENABLED[$arch] (${BENCHMARKS_PARSEC_ENABLED[$arch]})"
    fi
}

build_benchmarks_sumarray() {
    local arch="$1"

    echo "$(color green "Building test benchmark (sumarray) for $arch")"

    if [[ "$arch" = "x86_64" ]] ; then
        local makefile="Makefile.x86"
        export X86_CROSS_GCC_PREFIX="${BENCHMARKS_ARCH_COMPILER_PREFIX[$arch]}"
    else
        error_and_exit "Architecture $arch not supported for benchmark sumarray"
    fi
    pushd "${SCRIPT_DIR}/../benchmarks/sumarray" > /dev/null
    run_in_sandbox make -f "$makefile"
    popd > /dev/null
}

build_benchmarks_splash3() {
    local arch="$1"

    echo "$(color green "Building Splash3 benchmarks for $arch")"

    if [[ "$arch" = "x86_64" ]] ; then
        export X86_CROSS_GCC_PREFIX="${BENCHMARKS_ARCH_COMPILER_PREFIX[$arch]}"
    elif [[ "$arch" = "aarch64" ]] ; then
        export AARCH64_CROSS_GCC_PREFIX="${BENCHMARKS_ARCH_COMPILER_PREFIX[$arch]}"
    else
        error_and_exit "Architecture $arch not supported for splash3"
    fi

    check_splash3_gem5_directory_links

    for b in "${BENCHMARKS_SPLASH3_SELECTED[@]}" ; do
        (
            echo "$(color green "Build $b ARCH=$a")"
            cd "$(absolute_path "$BENCHMARKS_SPLASH3_DIR/codes/$b")"
            make -j $(get_num_threads_for_building) "ARCH=$arch"
        )
    done
}

check_splash3_gem5_directory_links() {
    if [[ ! -d "$(absolute_path "$BENCHMARKS_SPLASH3_DIR")" || ! -L "${GEM5_ROOT}/${BENCHMARKS_SPLASH3_DIR}" ]] ; then
        error_and_exit "Splash3 directory symlink '$(absolute_path "$BENCHMARKS_SPLASH3_DIR")' not found. Clone the repository in a directory out of ${GEM5_ROOT} and create a symbolic link to it in '$(dirname "$(absolute_path "$BENCHMARKS_SPLASH3_DIR")")', or disable these benchmarks (BENCHMARKS_SPLASH3_ENABLED[*]=no)."
    fi

    if [[ ! -d "$(absolute_path "$BENCHMARKS_SPLASH3_DIR")/codes/gem5-libs" ]] ; then
        local GEM5_LIBS_DIR="${GEM5_ROOT}/gem5_path/benchmarks/libs/"
        ln -s "$(realpath --relative-to="$(absolute_path "${BENCHMARKS_SPLASH3_DIR}/codes")" "$GEM5_LIBS_DIR")" "$(absolute_path "${BENCHMARKS_SPLASH3_DIR}")/codes/gem5-libs"
    fi
}

build_benchmarks_parsec() {
    local arch="$1"

    echo "$(color green "Building parsec benchmarks for $arch")"

    if [[ "$arch" = "x86_64" ]] ; then
        export X86_CROSS_GCC_PREFIX="${BENCHMARKS_ARCH_COMPILER_PREFIX[$arch]}"
    elif [[ "$arch" = "aarch64" ]] ; then
        export AARCH64_CROSS_GCC_PREFIX="${BENCHMARKS_ARCH_COMPILER_PREFIX[$arch]}"
    else
        error_and_exit "Architecture $arch not supported for parsec"
    fi

    check_parsec_gem5_directory_links

    if [[ "$arch" = "x86_64" ]] ; then
        (
            echo "$(color green "Build PARSEC for $arch")"
            cd "$(absolute_path "$BENCHMARKS_PARSEC_DIR")"
            ./parsecmgmt-env -a build -p all -c gcc-hooks
        )
    else
        echo "$(color red "Building PARSEC not implemented for $arch")"
    fi
}

check_parsec_gem5_directory_links() {
    if [[ ! -d "$(absolute_path "$BENCHMARKS_PARSEC_DIR")" || ! -L "${GEM5_ROOT}/${BENCHMARKS_PARSEC_DIR}" ]] ; then
        error_and_exit "Parsec directory symlink '$(absolute_path "$BENCHMARKS_PARSEC_DIR")' not found. Clone the repository in a directory out of ${GEM5_ROOT} and create a symbolic link to it in '$(dirname "$(absolute_path "$BENCHMARKS_PARSEC_DIR")")', or disable these benchmarks (BENCHMARKS_PARSEC_ENABLED[*]=no)."
    fi

    if [[ ! -d "$(absolute_path "$BENCHMARKS_PARSEC_DIR")/gem5-libs" ]] ; then
        GEM5_LIBS_DIR="${GEM5_ROOT}/gem5_path/benchmarks/libs/"
        ln -s "$(realpath --relative-to="$(absolute_path "${BENCHMARKS_PARSEC_DIR}")" "$GEM5_LIBS_DIR")" "$(absolute_path "${BENCHMARKS_PARSEC_DIR}")/gem5-libs"
    fi
}
