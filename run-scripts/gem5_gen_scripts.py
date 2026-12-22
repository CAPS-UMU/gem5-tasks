#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import importlib.util
import os
import shutil
import subprocess
import time
from pathlib import Path

import options
from gem5_config_utils import (
    config_describe_set_ignored_options,
    config_list_options,
    constant_options,
    print_config,
    snapshot_binary,
)
from gem5_run import (
    Derived,
    Vary,
    error,
    gem5_root,
    get_configs,
    known_options,
    mix_configs,
    replace_template,
    update,
)

def create_directory(d):
    if not os.path.exists(d):
        os.makedirs(d)
        print(f"Created ‘{d}’")
        return True
    else:
        print(f"‘{d}’ already exists")
        return False

def check_duplicate_outputs(configs):
    m = {}
    for conf in configs:
        od = options.output_directory(conf)
        m.setdefault(od, [])
        m[od].append(conf)
    for i in m:
        if len(m[i]) != 1:
            print_config(mix_configs(m[i]))
            error(f"Duplicate (${len(m[i])} times) output_directory: {options.output_directory(m[i][0])}")

def snapshot_binaries_config(conf):
    return update(conf, {
        options.gem5_exec_path_original: options.gem5_exec_path(conf),
        options.gem5_exec_path: Derived(lambda c: snapshot_binary(options.gem5_exec_path_original(c),
                                                                  options.gem5_exec_snapshots_dir(c))),
        options.gem5_exec_checkpoint_path_original: options.gem5_exec_checkpoint_path(conf),
        options.gem5_exec_checkpoint_path: Derived(lambda c: snapshot_binary(options.gem5_exec_checkpoint_path_original(c),
                                                                             options.gem5_exec_snapshots_dir(c))),
    })

def gen_scripts(c):
    # TODO: copy binary with timestamp

    output_directory = options.output_directory(c)
    created = create_directory(output_directory)
    if not created:
        return False

    with open(options.launchscript_template_filename(c), "r") as launchscript_template_file:
        with open(os.path.join(output_directory, options.launchscript_filename(c)), "w") as launchscript_file:
            template_text = launchscript_template_file.read()
            variables_text = "".join([o.launchscript_text_value(c) for o in config_list_options(c)])
            launchscript_file.write(template_text.replace("{{{variables}}}", variables_text))

    with open(os.path.join(output_directory, options.siminfo_filename(c)), "w") as siminfo_file:
        siminfo_file.write("[SimulationInfo]\n")
        for o in config_list_options(c):
            siminfo_file.write(o.siminfo_text_value(c))

    runscript_filename = os.path.join(output_directory, options.runscript_filename(c))
    with open(options.runscript_template_filename(c), "r") as runscript_template_file:
        with open(runscript_filename, "w") as runscript_file:
            template_text = runscript_template_file.read()
            variables_text = "".join([o.runscript_text_value(c) for o in config_list_options(c)]) + \
                "GEM5_OPTIONS_DETAILED=(\n" + \
                "\n".join([f"    {otv}" for otv in [o.gem5_option_text_value(c, "detailed") for o in config_list_options(c)] if otv != ""]) + \
                ")\n" + \
                "GEM5_OPTIONS_GENERAL=(\n" + \
                "\n".join([f"    {otv}" for otv in [o.gem5_option_text_value(c, "general") for o in config_list_options(c)] if otv != ""]) + \
                ")\n" + \
                "GEM5_OPTIONS_FULL_SYSTEM=(\n" + \
                "\n".join([f"    {otv}" for otv in [o.gem5_option_text_value(c, "full-system") for o in config_list_options(c)] if otv != ""]) + \
                ")\n" + \
                "GEM5_OPTIONS_SYSCALL_EMULATION=(\n" + \
                "\n".join([f"    {otv}" for otv in [o.gem5_option_text_value(c, "syscall-emulation") for o in config_list_options(c)] if otv != ""]) + \
                ")\n"
            runscript_file.write(template_text.replace("{{{variables}}}", variables_text))
    os.chmod(runscript_filename, 0o755)

    enqueue_script_filename = os.path.join(output_directory, "enqueue")
    with open(enqueue_script_filename, "w") as enqueue_script_file:
        partition = options.slurm_partition(c)
        if partition:
            partition_arg = f"    --partition={partition} \\\n"
        else:
            partition_arg = ""

        enqueue_script_file.write(f"#!/bin/bash\n")
        enqueue_script_file.write(
            f"exec sbatch \\\n" +
            # f"    --qos='deadlines' \\\n" +
            f"    --parsable \\\n" +
            partition_arg +
            f"    --cpus-per-task={options.cpus_per_task(c)} \\\n" +
            f"    {options.slurm_extra_options(c)} \\\n" +
            f"    -J '{options.output_directory_sub(c)}:{options.config_description(c)}' \\\n" +
            f"    -e '{os.path.join(output_directory, 'stderr')}' \\\n" +
            f"    -o '{os.path.join(output_directory, 'stdout')}' \\\n" +
            f"    " + args.enqueue_options + " \\\n" +
            f"    '{os.path.join(output_directory, options.runscript_filename(c))}' \\\n" +
            f"    " + args.simulate_options + " \\\n" +
            f"  | cut -d';' -f1 | tee '{os.path.join(output_directory, 'job_id')}'\n")
    os.chmod(enqueue_script_filename, 0o755)

    return True

def enqueue(c):
    cmd = [os.path.join(options.output_directory(c), "enqueue")]
    job_id = subprocess.check_output(cmd, encoding = "UTF-8").strip()
    return job_id

def parse_args(argsp = None):
    if argsp is None:
        argsp = argparse.ArgumentParser()
    argsp.add_argument("--enqueue", action="store_true", help="Submit scripts to SLURM")
    argsp.add_argument("--enqueue-options", type=str, default="", help="Extra options for sbatch")
    argsp.add_argument("--snapshot-binaries", action="store_true", help="Create snapshots of gem5_exec_path binaries")
    argsp.add_argument("--simplify-directories", action="store_true", help="Omit constant options from the description directories")
    argsp.add_argument("--list", action="store_true", help="List configs instead of generating scripts")
    argsp.add_argument("--list-mixed", action="store_true", help="List all configs mixed in one using Vary values, instead of generating scripts")
    argsp.add_argument("--config-file", type=str, default=os.path.join(gem5_root, "gem5_path/scripts/run-scripts/config.py"), help="Config file")
    argsp.add_argument("--simulate-options", type=str, default="", help="Extra options for simulate in enqueue script")
    argsp.add_argument("--queue-limit", type=int, help="If set, will use a SLURM array to limit the number of jobs that are allowed to run in parallel")
    args = argsp.parse_args()
    if args.queue_limit is not None and args.queue_limit < 1:
        argsp.error("--queue-limit must be at least 1")
    return args

def load_config_file(config_file):
    if config_file[-3:] != ".py":
        error(f"Invalid config file name '{config_file}'. Must end in '.py'")
    if not os.path.exists(args.config_file):
        error(f"Config file '{args.config_file}' not found.\nYou may want to create it using '{os.path.join(gem5_root, 'gem5_path/scripts/run-scripts/configs/examples/example_config.py')}' as a starting point. ")
    spec = importlib.util.spec_from_file_location("config", config_file)
    if spec == None:
        error(f"Invalid config file '{config_file}'.")
    config_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(config_module)


args = parse_args()

load_config_file(args.config_file)

configs = get_configs()

if args.list:
    for c in configs:
        print_config(c)
    print(f"{len(configs)} configurations.")

if args.list_mixed:
    print_config(mix_configs(configs))
    print(f"{len(configs)} configurations.")

if not (args.list or args.list_mixed):
    check_duplicate_outputs(configs)

    if args.snapshot_binaries:
        configs = [snapshot_binaries_config(c) for c in configs]

    for path in set([options.checkpoint_init_reuse_root_dir(c) for c in configs if options.checkpoint_init_reuse(c)]):
        if not os.path.exists(path):
            print("Warning: checkpoint_init_reuse is enabled but checkpoint_init_reuse_root_dir does not exist (%s)" % path)

    if args.simplify_directories:
        config_describe_set_ignored_options(constant_options(configs))

    not_generated = set()
    for c in configs:
        generated = gen_scripts(c)
        if generated is None:
            raise ValueError("Please remember to only return True or False from gen_scripts!")
        if not generated:
            not_generated.add(options.output_directory(c))

    if len(not_generated) > 0:
        print("Warning: some simulation directories were not generated to avoid overwriting files" )

    # Copy main config file to results, in case we want to get a high-level
    # view of how they were generated
    if configs:
        output_directory_base = options.output_directory_base(configs[0])
        shutil.copy(args.config_file, output_directory_base)

    job_ids = []
    if args.enqueue:
        use_job_array = (args.queue_limit is not None)

        if use_job_array:
            # We assume none of the important options change between configs
            ref_config = configs[0]
            out_dir_base = Path(options.output_directory_base(ref_config))

            array_template_file = Path(options.slurm_array_template_filename(ref_config))
            array_script_text = replace_template(array_template_file.read_text(), ref_config)
            array_script_file = out_dir_base / array_template_file.stem
            array_script_file.write_text(array_script_text)

            slurm_logs_dir = out_dir_base / "slurm_logs"
            slurm_logs_dir.mkdir()

            array_mapping_file = out_dir_base / "job_array_mapping"
            with array_mapping_file.open("w") as f:
                for array_id, c in enumerate(configs, start=1):
                    if options.output_directory(c) in not_generated:
                        continue
                    out_dir = Path(options.output_directory(c))

                    script_path = out_dir / "simulate"
                    f.write(f"{script_path} {args.simulate_options}\n")

                    # Because stdout and stderr can't easily be placed here
                    # when using a slurm array, symlink them instead
                    stdout_file = out_dir / "stdout"
                    stderr_file = out_dir / "stderr"
                    stdout_file.symlink_to(slurm_logs_dir / f"{array_id}.out")
                    stderr_file.symlink_to(slurm_logs_dir / f"{array_id}.err")


            submit_array_cmd = (f"sbatch --parsable -J {options.output_directory_sub(ref_config)}-array "
                                f"--array=1-{len(configs)}%{args.queue_limit} "
                                f"{options.slurm_extra_options(ref_config)} "
                                f"{args.enqueue_options} "
                                f"{array_script_file}")
            array_job_id = subprocess.run(submit_array_cmd, shell=True, check=True, stdout=subprocess.PIPE).stdout.decode().strip()
            job_ids.append(array_job_id)
        else:
            # Small delay to avoid overwheling slurm
            SECONDS_BETWEEN_ENQUEUES = 0.05
            print(f"Enqueuing jobs (will take ~{SECONDS_BETWEEN_ENQUEUES * len(configs):.2f}s)")
            for c in configs:
                if options.output_directory(c) in not_generated:
                    continue
                job_ids.append(enqueue(c))
                time.sleep(SECONDS_BETWEEN_ENQUEUES)

        print("Job ids: ", end = '')
        print(*job_ids)
