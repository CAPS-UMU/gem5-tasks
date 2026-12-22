#!/usr/bin/python3
# -*- coding: utf-8 -*-
from gem5_run import update, Derived, Vary, get_benchmarks, get_default_output_subdirectory, replace_template
from gem5_config_utils import config_describe, config_describe_abbrev, config_from_tasks_gem5, get_git_revision
from options import *
from options import gem5_root as gem5_root_option
from gem5_run import gem5_root
import os
import math

# Basic config options
base = {
    simulation_mode: "full-system",
    arch: Vary(*config_from_tasks_gem5("${ENABLED_ARCHITECTURES[@]}").split(" ")),
    protocol: Vary(*config_from_tasks_gem5("${ENABLED_PROTOCOLS[@]}").split(" ")),
    cpu_model: "DerivO3CPU", # or "TimingSimpleCPU"
    cpu_name: Derived(lambda c: f"{cpu_model(c)}_{num_cpus(c)}"),
    num_cpus: Vary(*[int(i) for i in config_from_tasks_gem5("${ENABLED_NUM_CPUS[@]}").split(" ")]),
    num_cpus_half: Derived(lambda c: math.ceil(num_cpus(c) / 2)),
    random_seed: 0,

    output_directory_root: Derived(lambda c: os.path.join(gem5_root_option(c), "results")),
    output_directory_sub: Derived(lambda c: get_default_output_subdirectory(output_directory_root(c))),
    output_directory_base: Derived(lambda c: os.path.join(output_directory_root(c), output_directory_sub(c))),
    config_description: Derived(config_describe),
    config_description_abbrev: Derived(config_describe_abbrev),
    output_directory: Derived(lambda c: os.path.join(output_directory_base(c), config_description(c))),

    gem5_exec_path: Derived(lambda c: os.path.join(gem5_root, config_from_tasks_gem5(f"$(get_gem5_binary {arch(c)} {protocol(c)} {build_type(c)})"))),
    gem5_exec_checkpoint_path: Derived(lambda c: os.path.join(gem5_root, config_from_tasks_gem5(f"$(get_gem5_binary {arch(c)} {protocol(c)} {checkpoint_build_type(c)})"))),
    m5_path: Derived(lambda c: os.path.join(gem5_root, "gem5_path", arch(c))),
    m5_arch: Derived(lambda c: {"x86_64": "X86",
                                "aarch64": "ARM",
                                "riscv": "riscv"}[arch(c)]),
    m5_arch: Derived(lambda c: {"x86_64": "X86",
                                "aarch64": "ARM",
                                "riscv": "riscv"}[arch(c)]),
    parsec_arch: Derived(lambda c: {"x86_64": "amd64-linux",
                                    "aarch64": "aarch64-linux", # TODO: CHECK
                                    "riscv": "riscv-linux" # TODO: CHECK
                                    }[arch(c)]),
    apptainer_sandbox: Derived(lambda c: os.path.join(gem5_root, s) if (s := config_from_tasks_gem5("${APPTAINER_SANDBOX}")) else ""),

    # Benchmark options
    benchmark: Vary(*get_benchmarks()),
    benchmark_name: Derived(lambda c: benchmark(c).name),
    benchmark_full_name: Derived(lambda c: benchmark(c).suite + "." + benchmark(c).name),
    benchmark_size: Derived(lambda c: benchmark(c).size),
    benchmark_subdir: Derived(lambda c: replace_template(benchmark(c).subdir_template, c)),
    benchmark_binary_suffix: "",
    benchmark_args_string: Derived(lambda c: benchmark(c).args_string),
    benchmark_input_filename: Derived(lambda c: replace_template(benchmark(c).input_filename_template, c) if benchmark(c).input_filename_template != None else None),
    benchmark_ld_preload: "",

    benchmark_binary: Derived(lambda c: replace_template(benchmark(c).binary_filename_template, c)),
    benchmark_options: Derived(lambda c: replace_template(benchmark(c).args_string, c)),
    benchmark_se_work_directory: Derived(lambda c: os.path.join(benchmarks_root_dir(c), benchmark_subdir(c))),
    benchmark_environment: Derived(lambda c:
                                   "M5_SIMULATOR=1\n" +
                                   replace_template(benchmark(c).environment_template, c) +
                                   "" ), # TODO: add options with launchscript_option=export

    # Benchmark disk image options
    benchmarks_mount_image: True,
    benchmarks_disk_image: Derived(lambda c: os.path.join(gem5_root, config_from_tasks_gem5(f"$(get_benchmarks_disk_image {arch(c)})"))),
    sanitized_bench_disk_image: Derived(lambda c: benchmarks_disk_image(c).rsplit("/", maxsplit=1)[1]),
    benchmarks_image_device: Derived(lambda c: {"x86_64": "/dev/sdb1",
                                                "aarch64": "/dev/sdb1",
                                                "riscv": "TODO"}[arch(c)]),
    benchmarks_image_mountpoint: "/benchmarks",
    # Benchmark source and working directories root (syscall-emulation), or benchmarks mountpoint (full-system)
    benchmarks_root_dir: Derived(lambda c: {
        "syscall-emulation": os.path.join(gem5_root, config_from_tasks_gem5("${BENCHMARKS_ROOT_DIR}")),
        "full-system": benchmarks_image_mountpoint(c),
    }[simulation_mode(c)]),

    # other
    gem5_root_option: gem5_root,
    kernel_binary: Derived(lambda c: os.path.join(gem5_root, config_from_tasks_gem5(f"$(get_kernel {arch(c)})"))),
    bootloader: Derived(lambda c: None if config_from_tasks_gem5(f"$(get_bootloader {arch(c)})") == "" else os.path.join(gem5_root, config_from_tasks_gem5(f"$(get_bootloader {arch(c)})"))),

    root_device: Derived(lambda c: config_from_tasks_gem5(f"${{ARCH_ROOT_DEVICE[{arch(c)}]}}")),
    os_disk_image: Derived(lambda c: os.path.join(gem5_root, config_from_tasks_gem5(f"$(get_base_image {arch(c)})"))),
    git_revision: Derived(get_git_revision),
    terminal_filename: Derived(lambda c: {"x86_64": "system.pc.com_1.device",
                                          "aarch64": "system.terminal",
                                          "riscv": "TODO"}[arch(c)]),
    arch_specific_opts: Derived(lambda c: config_from_tasks_gem5(f"${{ARCH_EXTRA_OPTIONS[{arch(c)}]}}")),
    checkpoint_boot_dir: Derived(lambda c: os.path.join(gem5_root, "gem5_path", arch(c), "checkpoints", "booted", f"{num_cpus(c)}_cores")),

    network_model: "simple", # or 'garnet2.0'
    network_topology: "Crossbar",
    network_mesh_rows: Derived(lambda c: int(math.sqrt(num_cpus(c)))),
    num_dirs: 1,
    memory_type: "DDR3_1600_8x8", # or 'DDR3_200cycles'  # DDR4_2400_8x8 CL16/16/16
    memory_size: Derived(lambda c: config_from_tasks_gem5(f"${{ARCH_MEMORY[{arch(c)}]}}")),

    # debug options
    enable_kvm: False, # Only available for x86_64
    debug_flags: "",
    build_type: Vary(*config_from_tasks_gem5("${ENABLED_BUILD_TYPES[@]}").split(" ")),
    checkpoint_build_type: Derived(lambda c: build_type(c)), # Use the same build type by default
    exit_at_roi_end: False,
    extra_detailed_args: "",
    proc_maps_file: "ckpt/proc_maps",
    disable_transparent_hugepages: False,

    # unnecesary options:
    launchscript_filename: "launch_script.rcS",
    siminfo_filename: "simulate.info",
    simout_filename: "simout.txt",
    simerr_filename: "simerr.txt",
    runscript_filename: "simulate",
    runscript_template_filename: os.path.join(gem5_root, "gem5_path/scripts/run-scripts/simulate.template"),
    launchscript_template_filename: os.path.join(gem5_root, "gem5_path/scripts/run-scripts/launchscript.template"),
    slurm_array_template_filename: os.path.join(gem5_root, "gem5_path/scripts/run-scripts/slurm_array.template"),
    checkpoint_init_subdir: "ckpt",
    checkpoint_init_reuse_root_dir: Derived(lambda c: os.path.join(gem5_root, "gem5_path", arch(c), "checkpoints", "init")),
    checkpoint_init_reuse: False,
    gem5_exec_snapshots_dir: Derived(lambda c: os.path.join(gem5_root, "gem5_path", "tmp-bin")),
    enable_prefetch: False,
    rm_ckpt_after_sim: False,

    # SLURM options. Increase cpus_per_task if your cluster limits the memory
    # per cpu and the simulations get OOM-killed
    slurm_partition: "",
    cpus_per_task: 1,
    slurm_extra_options: "",

    omp_threads: Derived(lambda c: num_cpus(c)),
}


# Cpu config templates
cpu_baseline = {}

# Cache config templates

cache_baseline = {
    cache_name: "DefaultCache",
    cache_l0i_size: 32 * 1024,
    cache_l0d_size: 32 * 1024,
    cache_l0i_assoc: 8,
    cache_l0d_assoc: 8,
    cache_l1i_size: 256 * 1024,
    cache_l1d_size: 256 * 1024,
    cache_l1i_assoc: 8,
    cache_l1d_assoc: 8,
    cache_l2_num_caches: Derived(lambda c: num_cpus(c)),
    cache_l2_size_per_cache: Derived(lambda c: 32 * 1024 * 1024 // num_cpus(c)),
    cache_l2_assoc: 16,
}

cache_test = update(cache_baseline, {
    cache_name: "TestCache",
    cache_l0i_size: 8 * 1024,
    cache_l0d_size: 8 * 1024,
    cache_l1i_size: 32 * 1024,
    cache_l1d_size: 32 * 1024,
    cache_l2_size_per_cache: Derived(lambda c: 256 * 1024 // num_cpus(c)),})

cache_small = update(cache_baseline, {
    cache_name: "SmallCache",
    cache_l0i_size: 4 * 1024,
    cache_l0d_size: 4 * 1024,
    cache_l1i_size: 32 * 1024,
    cache_l1d_size: 32 * 1024,
})

# Two-level protocols (e.g., MESI_Two_Level) do not accept the l0 options
cache_baseline_2level = update(cache_baseline, {
    cache_name: "DefaultTwoLevelCache",
    cache_l0i_size: None,
    cache_l0d_size: None,
    cache_l0i_assoc: None,
    cache_l0d_assoc: None,
    cache_l1i_size: 32 * 1024,
    cache_l1d_size: 32 * 1024,
    cache_l2_size_per_cache: Derived(lambda c: 8 * 1024 * 1024 // num_cpus(c)),
})

cache_alder_lake = update(cache_baseline, {
    cache_name: "AlderLake",

    cache_l0i_size: 32 * 1024,
    cache_l0i_assoc: 8,

    cache_l0d_size: 48 * 1024,
    cache_l0d_assoc: 12,

    cache_l1d_size: 1280 * 1024,
    cache_l1d_assoc: 10,
    cache_l1i_size: -1,
    cache_l1i_assoc: -1,

    cache_l2_size_per_cache: int(1.5 * 1024 * 1024),
    # cache_l2_size_per_cache: 3 * 1024 * 1024, # This would be more realistic?
    cache_l2_assoc: 12,
})

# https://chipsandcheese.com/p/intels-redwood-cove-baby-steps-are-still-steps
# https://chipsandcheese.com/p/a-look-into-intel-xeon-6s-memory
# "Redwood Cove is a minor upgrade over Intel’s prior Raptor Cove architecture
# from 2022. In turn, Raptor Cove is a nearly the same as 2021’s Golden Cove,
# sporting just a larger 2 MB L2 cache and higher maximum clock speeds at the
# cost of lower stability."
cache_redwood_cove = update(cache_baseline, {
    cache_name: "RedwoodCove",

    cache_l0i_size: 64 * 1024,
    cache_l0i_assoc: 16,

    cache_l0d_size: 48 * 1024,
    cache_l0d_assoc: 12,

    cache_l1d_size: 2 * 1024 * 1024,
    cache_l1d_assoc: 16,
    cache_l1i_size: -1,
    cache_l1i_assoc: -1,

    cache_l2_num_caches: Derived(lambda c: num_cpus(c)),
    # 480MB L3 over cores on the 6985P (4MB/slice)
    cache_l2_size_per_cache: 4 * 1024 * 1024,
    cache_l2_assoc: 16,
})

# Network topology
crossbar_topology = {
    network_topology: "Crossbar",
    network_mesh_rows: Derived(lambda c: int(math.sqrt(num_cpus(c)))),
    num_dirs: 1,
}
mesh_topology = {
    network_topology: "Mesh_XY",
    network_mesh_rows: Derived(lambda c: next(i for i in range(int(math.sqrt(num_cpus(c))), 0, -1) if num_cpus(c) % i == 0)),
    num_dirs: Derived(cache_l2_num_caches),
}
