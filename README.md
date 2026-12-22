# gem5-tasks

Custom scripts for managing gem5 (building the simulator, building benchmarks,
creating/restoring checkpoints, generating system configurations, enqueuing
simulation jobs, ...). They should work on unmodified gem5 (tested with v26.0),
and are meant to be adapted to support modified gem5 versions. They were
originally written by Ricardo Fernández-Pascual and Rubén Titos-Gil.

The system configuration part of these scripts relies on generating arguments
for the legacy `fs.py` script. If you intend on running simple
simulations, you should consider using
[gem5art](https://www.gem5.org/documentation/gem5art/introduction) instead.
The main thing we found hard to replicate with gem5art was checkpoint creation
and restoring with different CPU models, job enqueuing in clusters and
generation of many different configs.

## Installation

Place the scripts in `gem5_path/scripts`  inside your gem5 repo, and resources
(disk images, kernels, checkpoints) in `gem5_path/`. The scripts generate
results in `results/`. For example, to use them with the latest gem5 release:

```sh
git clone https://github.com/gem5/gem5.git
cd gem5

# You'll probably want to add gem5_path/ and results/ to your .gitignore
git clone git@github.com:CAPS-UMU/gem5-tasks.git gem5_path/scripts

# Optional, for easy access to the script
ln -s gem5_path/scripts/tasks-gem5/tasks-gem5 .
# To test the default config
cp gem5_path/scripts/tasks-gem5/tasks-gem5.template.config gem5_path/scripts/tasks-gem5/tasks-gem5.config
```

Requirements (in addition to everything already needed for gem5):

- `e2fsprogs` 1.43 or later (`debugfs` and `mke2fs`) and `fdisk` (`sfdisk`) for
  creating and modifying disk images, unless apptainer is used. Root privileges
  are not needed.

Apptainer can be used (`apptainer/gem5.def`) to get all commonly needed
requirements for working with gem5. Set `APPTAINER_SANDBOX` to use apptainer.

## Configuration

`tasks-gem5/tasks-gem5.config` overrides the defaults in
`tasks-gem5/tasks-gem5.defaults.config`.

The values used to generate simulations are set in `run-scripts/templates.py`
and in each config file (see `run-scripts/configs/examples`). Many of the
defaults in `templates.base` are read from the tasks-gem5 configuration.
`gem5_gen_scripts.py` (run directly or through
`tasks-gem5 generate-simulation-scripts`) reads a Python file that builds a
list of configurations. A configuration is a dict that sets options defined in
`options.py`.

Only x86_64 has been tested. aarch64 has not been tested with new gem5 versions.

## Usage

Run `gem5_path/scripts/tasks-gem5/tasks-gem5` without arguments to see all the
tasks and their options. The usual order is:

```sh
# Build gem5 binaries
./tasks-gem5 build

# Download the OS disk image and kernel
./tasks-gem5 get-base-resources

# Build the benchmarks and copy them into a separate disk image. The image is
# recreated each time, so files added to it by hand are lost
./tasks-gem5 update-benchmarks-image

# This takes hours for each number of cores in ENABLED_NUM_CPUS, but they only
# need to be created once
./tasks-gem5 create-boot-checkpoints

# Generate a directory in results/ for each simulation. Add --enqueue to submit
# them to SLURM, or execute the simulate script of each directory
./tasks-gem5 generate-simulation-scripts --config-file \
             gem5_path/scripts/run-scripts/configs/examples/example_config.py

# Check state of the simulations
./tasks-gem5 check-simulations
```

Each simulation needs 3 phases. The last two are run by the scripts created
with `generate-simulation-scripts`:

1. The boot checkpoint is created once per number of CPUs.
2. The init checkpoint is created by each simulation from the boot checkpoint,
   with a simple CPU model (usually KVM or AtomicSimpleCPU). The launch script
   mounts the benchmarks image and starts the benchmark, and gem5 takes a
   checkpoint at the first `work_begin` pseudo-instruction (benchmarks must
   call `m5_work_begin` at the beginning of their ROI).
3. The init checkpoint is restored with a detailed (and slower) CPU model and
   is run until the end of the ROI or until the benchmark exits.

KVM is disabled by default, so checkpoints are created with AtomicSimpleCPU.
Although KVM can be much faster, we found it was currently buggy for multi-core
CPUs. It can be enabled with `enable_kvm: True` in the config and
`create-boot-checkpoints --enable-kvm`.
