
# URLs starting with gem5-resource: are downloaded from gem5 resources using util/obtain-resource.py
RESOURCES_LIST=$( echo "
# arch   type        name                                 url
x86_64   base_image  x86-ubuntu-24.04-img                 gem5-resource:x86-ubuntu-24.04-img
x86_64   kernel      x86-linux-kernel-6.8.0-52-generic    gem5-resource:x86-linux-kernel-6.8.0-52-generic
" | grep -v '^ *#.*' | grep -v '^ *$' | tr -s ' ')

declare_task "get-base-resources" "Get base resources (disk images, kernels…). Options:
        --architecture X: Get only architecture X
        --overwrite: Overwrite existing files.
        --download: Download resources from the web.
        --use-shared: Link files from SHARED_RESOURCES_DIR (default if set)
"

task_get-base-resources() {
    local -a archs=("${ENABLED_ARCHITECTURES[@]}")
    local overwrite=no
    local mode=auto
    options="$(simpler_getopt "architecture:,overwrite,download,use-shared" "$@")"
    eval set -- "$options"
    while [[ $# -gt 0 ]] ; do
        if [[ "--architecture" == "$1" ]] ; then
            shift
            archs=("$1")
        elif [[ "--overwrite" == "$1" ]] ; then
            overwrite=yes
        elif [[ "--download" == "$1" ]] ; then
            mode=download
        elif [[ "--use-shared" == "$1" ]] ; then
            mode=link
        elif [[ "--" == "$1" ]] ; then
            true # ignore
        else
            error_and_exit "Unknown option '$1'"
        fi
        shift
    done
    if [[ "$mode" == "auto" ]] ; then
        if [[ -n "$SHARED_RESOURCES_DIR" ]] ; then
            mode=link
        else
            mode=download
        fi
    fi
    if [[ "$mode" == "link" ]] ; then
        [[ -d "$SHARED_RESOURCES_DIR" ]] || error_and_exit "SHARED_RESOURCES_DIR not found ('$SHARED_RESOURCES_DIR')"
        echo "$(color blue "Resources will be linked from ${SHARED_RESOURCES_DIR}")"
    else
        echo "$(color blue "Resources will be downloaded")"
    fi
    for arch in "${archs[@]}" ; do
        get_base_resources "$arch" "$overwrite" "$mode"
    done
}

get_base_resources() {
    local arch="$1"
    local overwrite="$2"
    local mode="$3"
    echo "Getting resources for $arch."

    get_base_resource "$arch" kernel "${ARCH_KERNEL[$arch]}" "$(get_kernel "$arch")" "$mode" "$overwrite"
    get_base_resource "$arch" base_image "${ARCH_BASE_IMAGE[$arch]}" "$(get_base_image "$arch")" "$mode" "$overwrite"
    if [[ -n "${ARCH_BOOTLOADER[$arch]}" ]] ; then
        get_base_resource "$arch" bootloader "${ARCH_BOOTLOADER[$arch]}" "$(get_bootloader "$arch")" "$mode" "$overwrite"
    fi
}

check_base_resource_known() {
    local arch="$1"
    local type="$2"
    local name="$3"
    echo "$RESOURCES_LIST" | grep -q "^${1} ${2} ${3} "
}

get_base_resource_url() {
    local arch="$1"
    local type="$2"
    local name="$3"
    echo "$RESOURCES_LIST" | grep "^${1} ${2} ${3} " | cut -d' ' -f4
}

get_base_resource() {
    local arch="$1"
    local type="$2"
    local name="$3"
    local destination="$4" # relative to $GEM5_ROOT
    local mode="$5"
    local overwrite="$6"

    if [[ -f "$(absolute_path "$destination")" && "$overwrite" != "yes" ]] ; then
        echo "$(color yellow "'$destination' already exists. Will not overwrite it.")"
    else
        if check_base_resource_known "$arch" "$type" "$name" ; then
            rm -f "$GEM5_ROOT/$destination" # remove the destination if it exists. This is important if it is a symbolic link to avoid accidentally overwritting the destination. Also it is important to avoid resolving the link before removing it.
            mkdir -p "$(dirname "$GEM5_ROOT/$destination")"
            if [[ "$mode" == "link" ]] ; then
                local src="${SHARED_RESOURCES_DIR}/${destination#gem5_path/}"
                echo "Linking '$src' to '$GEM5_ROOT/$destination'"
                ln -s "$src" "$GEM5_ROOT/$destination"
            elif [[ "$mode" == "download" ]] ; then
                local src="$(get_base_resource_url "$arch" "$type" "$name")"
                echo "Downloading '$src' to '$GEM5_ROOT/$destination'"
                download "$src" "$GEM5_ROOT/$destination"
                if [[ "$type" == "base_image" && "$arch" == "x86_64" ]] ; then
                    ( prepare_x86_base_image "$GEM5_ROOT/$destination" ) || { rm -f "$GEM5_ROOT/$destination" ; exit 1 ; }
                fi
            else
                error_and_exit "Mode '$mode' unknown."
            fi
        else
            error_and_exit "Resource '$name' of type $type for architecture '$arch' not known."
        fi
    fi
}

download() {
    local src="$1"
    local dst="$2"
    if [[ "$src" =~ ^gem5-resource: ]] ; then
        local gem5="$(absolute_path "$(find_built_gem5_binary_for_arch "${ENABLED_ARCHITECTURES[0]}")")"
        local tmp_dir="$(mktemp -d "${dst}.XXXXXX")"
        run_in_sandbox "$gem5" --outdir="$tmp_dir/m5out" "${GEM5_ROOT}/util/obtain-resource.py" "${src#gem5-resource:}" -p "$tmp_dir/resource" \
            && mv "$tmp_dir/resource" "$dst" && rm -rf "$tmp_dir" \
            || { rm -rf "$tmp_dir" ; error_and_exit "Cannot obtain '$src'." ; }
    elif [[ "$src" =~ .xz$ ]] ; then
        curl "$src" | unxz > "$dst"
    else
        curl "$src" > "$dst"
    fi || { rm -f "$dst" ; error_and_exit "Cannot download '$src'." ; }
}

# The gem5 resources images exit the simulation (hypercalls) in gem5_init.sh,
# after loading the kernel, and in after_boot.sh, before reading the script.
# Remove the first and replace after_boot.sh with gem5init (which runs as root
# with sudo). Our scripts also expect m5 in /sbin.
prepare_x86_base_image() {
    local image="$1"
    local tmp_dir="$(mktemp -d)"
    echo "Replacing after_boot.sh with gem5init in '$image'"
    run_in_sandbox debugfs -R "cat /usr/sbin/gem5_init.sh" "${image}?offset=$(get_partition_offset "$image" 2)" 2> /dev/null \
        | sed 's/^gem5-bridge hypercall 1$/# &/' > "$tmp_dir/gem5_init.sh"
    grep -q '^# gem5-bridge hypercall 1$' "$tmp_dir/gem5_init.sh" || error_and_exit "Unexpected contents of gem5_init.sh in '$image'"
    printf '#!/bin/bash\nsudo /sbin/gem5init\n' > "$tmp_dir/after_boot.sh"
    printf 'gem5 ALL=(ALL) NOPASSWD: ALL\n' > "$tmp_dir/sudoers"
    modify_disk_image "$image" 2 <<EOF_DEBUGFS
cd /usr/sbin
rm gem5_init.sh
write "$tmp_dir/gem5_init.sh" gem5_init.sh
sif gem5_init.sh mode 0100755
write "${SCRIPT_DIR}/../gem5init" gem5init
sif gem5init mode 0100755
symlink m5 /usr/local/bin/m5
cd /home/gem5
rm after_boot.sh
write "$tmp_dir/after_boot.sh" after_boot.sh
sif after_boot.sh mode 0100755
cd /etc/sudoers.d
write "$tmp_dir/sudoers" gem5
sif gem5 mode 0100440
EOF_DEBUGFS
    rm -rf "$tmp_dir"
}
