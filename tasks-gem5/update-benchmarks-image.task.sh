
declare_task "update-benchmarks-image" "Build benchmarks and update (or create) the benchmarks disk image. Options:
        --architecture X: Build only architecture X
"

# TODO: Add options to choose what benchmarks should be built.

task_update-benchmarks-image() {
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
        update_benchmarks_image "$a"
    done
}

update_benchmarks_image() {
    local arch="$1"

    # TODO: make this optional
    # First ensure that the benchmarks are built
    build_benchmarks "$arch"

    local image_name="$(absolute_path "$(get_benchmarks_disk_image "$arch")")"
    mkdir -p "$(dirname "$image_name")"
    local tmp_dir="$(mktemp -d "${image_name}.XXXXXX")"
    local contents="$tmp_dir/contents"

    mkdir -p "$contents/benchmarks"
    cp "$GEM5_ROOT/util/m5/build/$(get_m5_arch_name "$arch")/out/m5" "$contents/benchmarks/"
    copy_to_benchmarks_image "${SCRIPT_DIR}/../benchmarks" "$contents/test-progs"

    if [[ "${BENCHMARKS_PARSEC_ENABLED[$arch]}" = "yes-native" ]] ; then
        copy_to_benchmarks_image "$(absolute_path "$BENCHMARKS_PARSEC_DIR")" "$contents/parsec"
    fi
    if [[ "${BENCHMARKS_SPLASH3_ENABLED[$arch]}" = "yes-native" ]] ; then
        copy_to_benchmarks_image "$(absolute_path "$BENCHMARKS_SPLASH3_DIR")" "$contents/Splash-3"
    fi

    echo "$(color green "Creating benchmarks disk image ($image_name)")"
    create_disk_image "$tmp_dir/image" "$BENCHMARKS_DISK_IMAGE_SIZE" "benchmarks" "$contents"
    mv -f "$tmp_dir/image" "$image_name"
    rm -rf "$tmp_dir"
}

copy_to_benchmarks_image() {
    local src="$1"
    local dst="$2"
    echo "Copying '$src'"
    cp -a --reflink=auto "$src/." "$dst"
}

# Creates a disk image with a single partition with the contents of a directory
create_disk_image() {
    local image="$1"
    local size="$2"
    local label="$3"
    local contents="$4"
    truncate -s "$size" "$image"
    echo "2048,,L" | run_in_sandbox sfdisk -q "$image"
    local offset="$(get_partition_offset "$image" 1)"
    run_in_sandbox mke2fs -q -F -j -m0 -L "$label" -d "$contents" -E "offset=$offset,root_owner=0:0" \
           "$image" "$((($(stat -c %s "$image") - offset) / 1024))k"
}
