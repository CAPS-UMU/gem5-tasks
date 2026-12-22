#!/usr/bin/python3
# -*- coding: utf-8 -*-

from gem5_run import Benchmark

Benchmark(
        suite = "test-progs",
        name = "sumarray",
        size = "small",
        args_string = "-t${num_cpus} -a1048576",
        subdir_template = "test-progs/sumarray",
        binary_filename_template = "bin/x86/sumarray")

# PARSEC and splash2
for (suite, name) in [
        ("parsec", "blackscholes"),
        ("parsec", "bodytrack"),
        ("parsec", "canneal"),
        ("parsec", "dedup"),
        ("parsec", "facesim"),
        ("parsec", "ferret"),
        ("parsec", "fluidanimate"),
        ("parsec", "freqmine"),
        #("parsec", "netdedup"),   # Does not work or x86 or arm
        #("parsec", "netferret"),  # Does not work for arm, huge variability for x86
        #("parsec", "netstreamcluster"),  # Does not work for arm, huge variability for x86
        ("parsec", "raytrace"),
        ("parsec", "streamcluster"),
        ("parsec", "swaptions"),
        ("parsec", "vips"),
        ("parsec", "x264"),
        ("splash2", "barnes"),
        ("splash2", "cholesky"),
        ("splash2", "fft"),
        ("splash2", "fmm"),
        ("splash2", "lu_cb"),
        ("splash2", "lu_ncb"),
        ("splash2", "ocean_cp"),
        ("splash2", "ocean_ncp"),
        ("splash2", "radiosity"),
        ("splash2", "radix"),
        ("splash2", "raytrace"),
        ("splash2", "volrend"),
        ("splash2", "water_nsquared"),
        ("splash2", "water_spatial"),
]:
    for size in ["test", "simdev", "simsmall", "simmedium", "simlarge"]:
        Benchmark(
            suite = suite,
            name = name,
            size = size,
            args_string = f"-a run -c gcc-hooks -p {suite}.{name} -i {size} -n ${{num_cpus}}",
            subdir_template = "parsec",
            binary_filename_template = "parsecmgmt-env",
            environment_template = "LD_LIBRARY_PATH=${benchmarks_root_dir}/parsec/pkgs/libs/hooks/inst/${parsec_arch}.gcc-hooks/lib/\n")

# Splash2x (from PARSEC ditribution)
for (name, size, subdir, args, input) in [
        ("barnes",         "simsmall",  "apps",    "${num_cpus}", "inputs/input.simsmall.${num_cpus}"),
        ("barnes",         "simmedium", "apps",    "${num_cpus}", "inputs/input.simmedium.${num_cpus}"),
        ("barnes",         "simlarge",  "apps",    "${num_cpus}", "inputs/input.simlarge.${num_cpus}"),
        ("cholesky",       "simsmall",  "kernels", "-p${num_cpus}", "inputs/tk29.O"),
        ("cholesky",       "simmedium", "kernels", "-p${num_cpus}", "inputs/tk29.O"),
        ("cholesky",       "simlarge",  "kernels", "-p${num_cpus}", "inputs/tk29.O"),
        ("fft",            "simsmall",  "kernels", "-m20 -p${num_cpus}", None),
        ("fft",            "simmedium", "kernels", "-m22 -p${num_cpus}", None),
        ("fft",            "simlarge",  "kernels", "-m24 -p${num_cpus}", None),
        ("fmm",            "simsmall",  "apps",    "${num_cpus}", "inputs/input.simlarge.${num_cpus}"),
        ("fmm",            "simmedium", "apps",    "${num_cpus}", "inputs/input.simlarge.${num_cpus}"),
        ("fmm",            "simlarge",  "apps",    "${num_cpus}", "inputs/input.simlarge.${num_cpus}"),
        ("lu_cb",          "simsmall",  "kernels", "-p${num_cpus} -n512 -b16", None),
        ("lu_cb",          "simmedium", "kernels", "-p${num_cpus} -n1024 -b16", None),
        ("lu_cb",          "simlarge",  "kernels", "-p${num_cpus} -n2048 -b16", None),
        ("lu_ncb",         "simsmall",  "kernels", "-p${num_cpus} -n512 -b16", None),
        ("lu_ncb",         "simmedium", "kernels", "-p${num_cpus} -n1024 -b16", None),
        ("lu_ncb",         "simlarge",  "kernels", "-p${num_cpus} -n2048 -b16", None),
        ("ocean_cp",       "simsmall",  "apps",    "-n514 -p${num_cpus} -e1e-07 -r20000 -t28800", None),
        ("ocean_cp",       "simmedium", "apps",    "-n1026 -p${num_cpus} -e1e-07 -r20000 -t28800", None),
        ("ocean_cp",       "simlarge",  "apps",    "-n2050 -p${num_cpus} -e1e-07 -r20000 -t28800", None),
        ("ocean_ncp",      "simsmall",  "apps",    "-n514 -p${num_cpus} -e1e-07 -r20000 -t28800", None),
        ("ocean_ncp",      "simmedium", "apps",    "-n1026 -p${num_cpus} -e1e-07 -r20000 -t28800", None),
        ("ocean_ncp",      "simlarge",  "apps",    "-n2050 -p${num_cpus} -e1e-07 -r20000 -t28800", None),
        ("radiosity",      "simsmall",  "apps",    "-bf 1.5e-1 -batch -room -p ${num_cpus}", None),
        ("radiosity",      "simmedium", "apps",    "-bf 1.5e-2 -batch -room -p ${num_cpus}", None),
        ("radiosity",      "simlarge",  "apps",    "-bf 1.5e-3 -batch -room -p ${num_cpus}", None),
        ("radix",          "simsmall",  "kernels", "-p${num_cpus} -r4096 -n4194304 -m2147483647", None),
        ("radix",          "simmedium", "kernels", "-p${num_cpus} -r4096 -n16777216 -m2147483647", None),
        ("radix",          "simlarge",  "kernels", "-p${num_cpus} -r4096 -n67108864 -m2147483647", None),
        ("raytrace",       "simsmall",  "apps",    "-s -p${num_cpus} -a8 inputs/teapot.env", None),
        ("raytrace",       "simmedium", "apps",    "-s -p${num_cpus} -a2 inputs/balls4.env", None),
        ("raytrace",       "simlarge",  "apps",    "-s -p${num_cpus} -a8 inputs/balls4.env", None),
        ("volrend",        "simsmall",  "apps",    "${num_cpus} inputs/head-scaleddown4 20", None),
        ("volrend",        "simmedium", "apps",    "${num_cpus} inputs/head-scaleddown2 50", None),
        ("volrend",        "simlarge",  "apps",    "${num_cpus} inputs/head-scaleddown2 100", None),
        ("water_nsquared", "simsmall",  "apps",    "${num_cpus}", "inputs/input.simsmall.${num_cpus}"),
        ("water_nsquared", "simmedium", "apps",    "${num_cpus}", "inputs/input.simmedium.${num_cpus}"),
        ("water_nsquared", "simlarge",  "apps",    "${num_cpus}", "inputs/input.simlarge.${num_cpus}"),
        ("water_spatial",  "simsmall",  "apps",    "${num_cpus}", "inputs/input.simsmall.${num_cpus}"),
        ("water_spatial",  "simmedium", "apps",    "${num_cpus}", "inputs/input.simmedium.${num_cpus}"),
        ("water_spatial",  "simlarge",  "apps",    "${num_cpus}", "inputs/input.simlarge.${num_cpus}"),
]:
    Benchmark(
        suite = "splash2x",
        name = name,
        size = size,
        args_string = args,
        subdir_template = f"parsec/ext/splash2x/{subdir}/{name}",
        binary_filename_template = f"inst/${{parsec_arch}}.gcc-hooks/bin/{name}",
        input_filename_template = input,
        environment_template = "LD_LIBRARY_PATH=${benchmarks_root_dir}/parsec/pkgs/libs/hooks/inst/${parsec_arch}.gcc-hooks/lib/\n")

# Splash-3
for (name, subdir, exe_name, args, input) in [
    ("barnes",         "apps/barnes",                          "BARNES",         "", "inputs/n16384-p${num_cpus}"),
    ("cholesky",       "kernels/cholesky",                     "CHOLESKY",       "-p${num_cpus}", "inputs/tk15.O"),
    ("fft",            "kernels/fft",                          "FFT",            "-p${num_cpus} -m16", None),
    ("fmm",            "apps/fmm",                             "FMM",            "", "inputs/input.${num_cpus}.16384"),
    ("lu_cb",          "kernels/lu/contiguous_blocks",         "LU",             "-p${num_cpus} -n512", None),
    ("lu_ncb",         "kernels/lu/non_contiguous_blocks",     "LU",             "-p${num_cpus} -n512", None),
    ("ocean_cp",       "apps/ocean/contiguous_partitions",     "OCEAN",          "-p${num_cpus} -n258", None),
    ("ocean_ncp",      "apps/ocean/non_contiguous_partitions", "OCEAN",          "-p${num_cpus} -n258", None),
    ("radiosity",      "apps/radiosity",                       "RADIOSITY",      "-p ${num_cpus} -ae 5000 -bf 0.1 -en 0.05 -room -batch", None),
    ("radix",          "kernels/radix",                        "RADIX",          "-p${num_cpus} -n1048576", None),
    ("raytrace",       "apps/raytrace",                        "RAYTRACE",       "-p${num_cpus} -m64 inputs/car.env", None),
    ("volrend",        "apps/volrend",                         "VOLREND",        "${num_cpus} inputs/head 8", None),
    ("water_nsquared", "apps/water-nsquared",                  "WATER-NSQUARED", "${num_cpus}", "inputs/n512-p${num_cpus}"),
    ("water_spatial",  "apps/water-spatial",                   "WATER-SPATIAL",  "${num_cpus}", "inputs/n512-p${num_cpus}"),
]:
    Benchmark(
        suite = "splash3",
        name = name,
        size = "recommended",
        args_string = args,
        subdir_template = f"Splash-3/codes/{subdir}",
        binary_filename_template = f"build/${{arch}}/{exe_name}",
        input_filename_template = input)
