#!/usr/bin/python3
# -*- coding: utf-8 -*-

from gem5_run import Option, Benchmark, set_options_module

set_options_module(locals()) # create variables in this scope for the Options defined below

# Basic options
Option("gem5_root", str,
       gem5_option_use = "no",
       runscript_option = "yes:GEM5_ROOT",
       siminfo_exclude = True)
Option("arch", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       descr_dir = "{value}")
Option("m5_arch", str, # derived from arch, but a different notation
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("parsec_arch", str, # derived from arch, but a different notation
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("protocol", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       descr_dir = "{value}")
Option("cpu_model", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       descr_dir = "{value}")
Option("cpu_name", str,
       gem5_option_use = "no",
       descr_dir = "{value}",
       descr_abbrev = "CPU")
Option("num_cpus", int,
       gem5_option_use = "general",
       launchscript_option = "yes",
       descr_dir = "{value}p")
Option("num_cpus_half", int, # derived as num_cpus / 2 rounded up
       gem5_option_use = "no",
       runscript_option = "omit")
Option("output_directory_root", str,
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("output_directory_sub", str,
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("output_directory_base", str,
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("config_description", str,
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("output_directory", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("random_seed", int,
       gem5_option_use = "no",
       launchscript_option = "yes",
       descr_dir = "{value}")
Option("git_revision", str,
       gem5_option_use = "no",
       launchscript_option = "yes")
Option("simulation_mode", str, # full-system or syscall-emulation
       gem5_option_use = "no",
       descr_dir = "{value}")
Option("launchscript_filename", str, # unnecesary
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("siminfo_filename", str, # unnecesary
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("simout_filename", str, # unnecesary
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("simerr_filename", str, # unnecesary
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("runscript_filename", str, # unnecesary
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("runscript_template_filename", str, # unnecesary
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("launchscript_template_filename", str, # unnecesary
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("slurm_array_template_filename", str, # unnecesary
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("apptainer_sandbox", str,
       gem5_option_use = "no",
       siminfo_exclude=True)
Option("cpus_per_task", int,
       gem5_option_use= "no",
       runscript_option="omit",
       siminfo_exclude=True)
Option("slurm_partition", str,
       gem5_option_use= "no",
       runscript_option="omit",
       siminfo_exclude=True)
Option("slurm_extra_options", str, # extra sbatch options, e.g. "--hint=nomultithread"
       gem5_option_use= "no",
       runscript_option="omit",
       siminfo_exclude=True)

Option("gem5_exec_path", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("gem5_exec_checkpoint_path", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("gem5_exec_path_original", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("gem5_exec_checkpoint_path_original", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("gem5_exec_snapshots_dir", str,
       gem5_option_use = "no",
       runscript_option = "omit",
       siminfo_exclude = True)
Option("m5_path", str,
       gem5_option_use = "no",
       runscript_option = "export:M5_PATH",
       siminfo_exclude = True)

# Debug options
Option("enable_kvm", bool,
       gem5_option_use = "no",
       launchscript_option = "yes",
       siminfo_exclude = True)
Option("debug_start_tick", int,
       gem5_option_use = "no", # special treatment in simulate.template
       runscript_option = "yes",
       gem5_option = "debug-start",
       siminfo_exclude = True)
Option("debug_end_tick", int,
       gem5_option_use = "no", # special treatment in simulate.template
       runscript_option = "yes",
       gem5_option = "debug-end",
       siminfo_exclude = True)
Option("debug_flags", str,
       gem5_option_use = "no", # special treatment in simulate.template
       runscript_option = "yes",
       siminfo_exclude = True)
Option("build_type", str, # 'opt', 'fast', 'debug'
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("checkpoint_build_type", str, # 'opt', 'fast', 'debug'
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("exit_at_roi_end", bool,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("extra_detailed_args", str,
       gem5_option_use = "no")
Option("proc_maps_file", str,
       gem5_option_use = "no")
Option("disable_transparent_hugepages", bool,
       gem5_option_use = "no",
       launchscript_option = "yes")

# Boot options
Option("kernel_binary", str,
       gem5_option = "kernel",
       gem5_option_use = "full-system",
       runscript_option = "yes",
       siminfo_exclude = True)
Option("bootloader", str,
       gem5_option_use = "full-system",
       siminfo_exclude = True)
Option("root_device", str,
       gem5_option_use = "full-system",
       siminfo_exclude = True)
Option("os_disk_image", str,
       gem5_option = "disk-image",
       gem5_option_use = "full-system",
       runscript_option = "yes",
       siminfo_exclude = True)
Option("terminal_filename", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("arch_specific_opts", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("checkpoint_boot_dir", str,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("checkpoint_init_subdir", str, # unnecesary
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("checkpoint_init_reuse", bool,
       gem5_option_use = "no",
       siminfo_exclude = True)
Option("checkpoint_init_reuse_root_dir", str,
       gem5_option_use = "no",
       siminfo_exclude = True)

# Benchmark options
Option("benchmark", Benchmark,
       gem5_option_use = "no",
       runscript_option = "omit")
Option("benchmark_name", str,
       gem5_option_use = "no",
       runscript_option = "omit")
Option("benchmark_full_name", str,
       gem5_option_use = "no",
       runscript_option = "omit",
       descr_dir = "{value}")
Option("benchmark_size", str,
       gem5_option_use = "no",
       runscript_option = "omit",
       descr_dir = "{value}")
Option("benchmark_subdir", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmark_binary_suffix", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       runscript_option = "omit")
Option("benchmark_args_string", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmark_input_filename", str,
       gem5_option = "input",
       gem5_option_use = "syscall-emulation",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmark_input_filename", str,
       gem5_option = "input",
       gem5_option_use = "syscall-emulation",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmark_ld_preload", str,
       gem5_option_use = "no",
       launchscript_option = "export:LD_PRELOAD",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmark_binary", str,
       gem5_option = "cmd",
       gem5_option_use = "syscall-emulation",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmark_options", str,
       gem5_option = "options",
       gem5_option_use = "syscall-emulation",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmark_se_work_directory", str,
       gem5_option_use = "no",
       launchscript_option = "omit",
       siminfo_exclude = True)
Option("benchmark_environment", str, # Format: concatenation of "VAR=VALUE\n" for each VAR
       gem5_option_use = "no",
       launchscript_option = "yes",
       siminfo_exclude = True)

# Benchmark source and working directories root
Option("benchmarks_root_dir", str,
       gem5_option_use = "no",
       runscript_option = "yes",
       siminfo_exclude = True)

# Benchmark disk image options
Option("benchmarks_mount_image", bool,
       gem5_option_use = "no",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmarks_disk_image", str,
       gem5_option = "disk-image",
       gem5_option_use = "full-system",
       runscript_option = "yes",
       siminfo_exclude = True,
)
Option("sanitized_bench_disk_image", str,
       # descr_abbrev="",
       gem5_option_use="no")
Option("benchmarks_image_device", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")
Option("benchmarks_image_mountpoint", str,
       gem5_option_use = "no",
       launchscript_option = "yes",
       siminfo_exclude = True,
       runscript_option = "omit")

# Other
Option("network_model", str,
       gem5_option = "network")
Option("network_topology", str,
       gem5_option = "topology",
       descr_dir = "{value}",
       # descr_abbrev = "t"
)
Option("network_mesh_rows", int,
       gem5_option = "mesh-rows")
Option("num_dirs", int,
       gem5_option = "num-dirs")
Option("memory_type", str,
       gem5_option = "mem-type")
Option("memory_size", str,
       gem5_option = "mem-size",
       gem5_option_use = "general")

# Cache options
Option("cache_name", str,
       gem5_option_use = "no",
       descr_dir = "{value}")
Option("cache_l0i_size", int,
       gem5_option = "l0i_size")
Option("cache_l0d_size", int,
       gem5_option = "l0d_size")
Option("cache_l0i_assoc", int,
       gem5_option = "l0i_assoc")
Option("cache_l0d_assoc", int,
       gem5_option = "l0d_assoc")
Option("cache_l1i_size", int,
       gem5_option = "l1i_size")
Option("cache_l1d_size", int,
       gem5_option = "l1d_size")
Option("cache_l1i_assoc", int,
       gem5_option = "l1i_assoc")
Option("cache_l1d_assoc", int,
       gem5_option = "l1d_assoc")
Option("cache_l2_num_caches", int,
       gem5_option = "num-l2caches")
#Option("cache_l2_size_total", int,
#       gem5_option_use = "no") # must be cache_l2_size_per_cache * cache_l2_num_caches
Option("cache_l2_size_per_cache", int,
       gem5_option = "l2_size") # must be cache_l2_size_total / cache_l2_num_caches
Option("cache_l2_assoc", int,
       gem5_option = "l2_assoc")

# Prefetcher on L0... there is no implementation for other caches
Option("enable_prefetch", bool,
       gem5_option = "enable-prefetch")

Option("rm_ckpt_after_sim", bool,
       gem5_option_use = "no",
       runscript_option = "yes",
       siminfo_exclude = True)
Option("omp_threads", int,
       gem5_option_use = "no",
       launchscript_option = "export_formatted:d:OMP_NUM_THREADS",
       runscript_option = "omit")

# descr_abbrev pseudoption
Option("config_description_abbrev", str,
       runscript_option = "omit",
       gem5_option_use = "no",
       descr_dir = "{value}")
