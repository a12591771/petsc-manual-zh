(test_harness)=

# PETSc测试系统

PETSc测试系统包括：

- 教程和测试源文件末尾的格式化注释，用于描述要运行的测试。
- *测试生成器*（`config/gmakegentest.py`）解析教程和测试源文件，并生成 makefile 和 shell 脚本。它由 make 系统自动调用，通常不直接运行。
- *PETSc 测试框架*由 makefile 和 shell 脚本组成，用于运行可执行文件，并提供日志记录和报告等功能。

关于如何使用测试框架的详细说明，见 {ref}`用户手册 <sec_runningtests>`。{any}`pipelines` 使用该测试系统。

## PETSc 测试描述语言

PETSc 测试和教程的源文件末尾包含一种简单的描述语言，用于指定运行由该源文件编译生成的可执行文件所需的测试和子测试。文件的一般结构如下：

```
static const char help[] = "A simple MOAB example\n";

...
<source code>
...

/*TEST
   build:
     requires: moab
   testset:
     suffix: 1
     requires: !complex
   testset:
     suffix: 2
     args: -debug -fields v1,v2,v3
     test:
     test:
       args: -foo bar
TEST*/
```

在这种描述语言中，一个*测试*包含以下内容：

- 单个 shell 脚本

- 单个 makefile

- 一个表示*预期结果*的输出文件。虽然不常见，但一个测试也可以有多个输出文件。

- 两个或更多命令测试，通常包括：

  - 一个或多个运行可执行文件的 `mpiexec` 测试
  - 一个或多个将输出与预期结果进行比较的 `diff` 测试

我们的语言还支持 *testset*，用于定义一个全新的测试，或在单个测试中定义多个可执行文件运行与差异比较测试。核心的可执行文件运行与差异比较组合大致如下：

```console
$ mpiexec -n 1 ../ex1 1> ex1.tmp 2> ex1.err
$ diff ex1.tmp output/ex1.out 1> diff-ex1.tmp 2> diff-ex1.err
```

实际使用中，测试框架还需要执行各种日志记录和计数；下文将进一步说明。输入语言支持简单而灵活的测试控制。

(test_harness_data)=

### 某些测试所需的数据文件

有些测试所需的矩阵或网格对于 PETSc 主 Git 仓库来说过大。仓库 [datafiles](https://gitlab.com/petsc/datafiles) 包含测试套件所需的全部测试文件。要运行这些测试，必须先克隆 datafiles 仓库，再设置环境变量 `DATAFILESPATH`。对于这类测试，应指定 `requires: datafilespath`。

### 运行时语言选项

每个测试文件的末尾都有一个带标记的注释块，用于描述要运行的测试。测试由一组受支持的关键字配置。

该语言的设计目标是：

- 尽可能精简，最简单的测试只需一个关键字；
- 不依赖文件名，因此重命名文件时无需重写测试；
- 直观易用。

为实现第二个目标，文件名的 *basestring* 定义为去掉扩展名后的文件名；例如，文件名为 `ex1.c` 时，*basestring* 为 `ex1`。

基于以上背景，这些关键字如下。

- **testset** 或 **test**：（*必需*）

  - 顶层必须指定一个测试或测试集。其他关键字均作为该项的子项。

- **suffix**：（*可选*；*默认值：* `suffix=""`）

  - 后缀为空字符串时，测试名称为 `testname = basestring`；否则为 `testname = basestring + "_" + suffix`。
  - 只能在顶层测试节点中指定。

- **output_file**：（*可选*；*默认值：* `output_file = "output/" + testname + ".out"`）

  - 指定包含*测试预期输出*的参考文件。测试运行的输出会通过差异比较工具与该文件进行比较。
  - 路径相对于源文件所在目录，文件应位于 `output` 子目录中（例如 `output/ex1.out`）。

- **nsize**：（*可选*；*默认值：* `nsize=1`）

  - 此整数作为进程数传递给 mpiexec，即 `mpiexec -n nsize`。

- **args**：（*可选*；*默认值：* `""`）

  - 这些参数会传递给可执行文件。

- **diff_args**：（*可选*；*默认值：* `""`）

  - 这些参数会传递给测试差异比较阶段使用的 `lib/petsc/bin/petscdiff` 脚本。例如，`-j` 可启用浮点数测试。

- **TODO**：（*可选*；*默认值：* `False`）

  - 将此布尔值设为 `True` 后，测试仍会列入测试框架，但根据 TAP 标准只报告为 TODO。也可以附加字符串，说明将该测试标记为 TODO 的原因。
  - 测试框架会生成一个运行脚本，便于手动修改并运行。

- **filter**：（*可选*；*默认值：* `""`）

  - 有时只需将输出的一部分与预期结果进行比较。使用此关键字后，测试会先筛选可执行文件的输出，再将筛选结果与 `output_file` 比较。
  - 此关键字的值是要运行的命令，例如 `grep foo` 或 `sort -nr`。
  - **注意：不推荐用这种方式测试错误输出。请改为参阅** {ref}`testing errors <sec_testing_error_testing>` **一节。** 如果 filter 以 `Error:` 开头，测试框架会将该测试视为针对 `stderr` 输出的测试，并相应设置要测试的错误代码和输出。

- **filter_output**：（*可选*；*默认值：* `""`）

  - 有时筛选输出文件有助于统一测试结果。例如，为处理并行输出带来的问题，需要同时对测试示例的输出和输出文件排序（因为 sort 在不同机器上的输出可能不同）。此功能的用法与 filter 相同。

- **localrunfiles**：（*可选*；*默认值：* `""`）

  - 有些测试需要源代码树中维护的运行时文件。此列表以空格分隔，其中列出的文件会复制到测试目录，以便可执行文件能够找到它们。如果列出的是目录而非文件，则会复制整个目录（目前仅支持一个目录）。
  - 这些文件由测试生成器复制，不会通过创建 makefile 依赖项来处理。

- **temporaries**：（*可选*；*默认值：* `""`）

  - 有些测试会生成临时文件，供 filter 读取并与预期结果比较。此列表以空格分隔，其中列出的文件会在测试运行前清除，以免读取到过期的临时文件。

- **requires**：（*可选*；*默认值：* `""`）

  - 这是以空格分隔的运行要求列表（不是构建要求；请参阅下面的“构建要求”）。
  - 一般而言，该语言通过 `! => not` 和 `, => and` 支持 `not` 和 `and` 构造。
  - 对于所有 `-n 1` 示例，MPIUNI 都应当适用，因此无需将其列入需求列表。
  - 有些测试需要使用环境变量 `DATAFILESPATH` 指定目录中的矩阵或网格。这类测试需指定 `requires: datafilespath`。参见 {any}`test harness data<test_harness_data>`。
  - 对包和功能的要求会检查相应的 `PETSC_HAVE_*` 定义。例如，`requires: mpi_gpu_aware` 会检查 `PETSC_HAVE_MPI_GPU_AWARE`，而 `requires: superlu_dist` 会检查外部包。例外包括 `requires: complex` 和 `requires: debug`，它们分别检查 `PETSC_USE_COMPLEX` 和 `PETSC_USE_DEBUG`；`requires: fortran` 检查 `PETSC_USE_FORTRAN_BINDINGS`，例如用于调用 Fortran 代码的 C 测试。
  - 可以使用在 `petscpkg_version.h` 中生成的比较宏检查包版本，例如 `requires: superlu_dist superlu_dist_version_ge(9,0,0)`。名称不区分大小写，也可以使用完整的 `PETSC_PKG_` 前缀，因此 `PETSC_PKG_SUPERLU_DIST_VERSION_GE(9,0,0)` 与之等价。支持 `eq`、`lt`、`le`、`gt` 和 `ge` 比较，也支持使用 `!` 表示否定。宏调用内部不得包含空格。
  - `defined(...)` 语法用于检查 `petscconf.h` 中的精确变量，例如 `defined(PETSC_USE_INFO)`。

- **timeoutfactor**：（*可选*；*默认值：* `"1"`）

  - 此参数用于延长单个测试的默认超时时间。实际超时时间按以下公式计算：`timeout=(default timeout) x (timeoutfactor)`。
  - 测试运行时间有上限，具体值见 `"config/petsc_harness.sh"` 文件顶部。将 `TIMEOUT` 参数传递给 `gmakefile` 可覆盖该上限。

- **env**：（*可选*；*默认值：* `env=""`）

  - 此参数用于为测试设置环境变量。其值会原样复制到运行脚本中，并在其他变量之前定义和导出。

  - `env:` 块中定义的变量由运行脚本的 shell 展开和处理。除将内容按行拆分为单独的声明外，不会进行其他预处理。因此，特殊字符必须在 `TEST` 块中正确转义。

  - `env:` 关键字可以定义多次，后续声明会追加到已有声明之后。也可以在同一个 `env:` 块中定义多个环境变量。以测试 `ex1.c` 为例：

    ```yaml
    test:
      env: FOO=1 BAR=1

    # equivalently
    test:
      env: FOO=1
      env: BAR=1
    ```

    生成的运行命令如下：

    ```console
    $ export FOO=1; export BAR=1; ./ex1
    ```

  - 运行脚本会按照变量在 `TEST` 块中定义的顺序展开 `env:` 块中的变量。因此，后定义的变量可以引用先前定义的变量：

    ```yaml
    test:
      env: FOO='hello' BAR=${FOO}
    ```

    生成的运行命令如下：

    ```console
    $ export FOO='hello'; export BAR=${FOO}; ./ex1
    # expanded by shell to
    $ export FOO='hello'; export BAR='hello'; ./ex1
    ```

    这也意味着：

    ```yaml
    test:
      env: FOO=1 FOO=0
    ```

    results in

    ```console
    $ export FOO=1; export FOO=0; ./ex1
    ```

### 其他规格说明

除上述关键字外，还支持以下语法：

- **for 循环**：使用 `{{值列表}}` 可遍历以空格分隔的值列表。`nsize` 和 `args` 均支持此语法。例如：

  ```
  nsize: {{1 2 4}}
  args: -matload_block_size {{2 3}shared output}
  ```

  此处假设不同的 `-matload_block_size` 值会产生相同的输出，因此只需一个输出文件。

  如果不同迭代产生的输出各不相同，则需指定 `separate output`：

  ```
  args: -matload_block_size {{2 3}separate output}
  ```

  此时，每个循环值都会生成一个单独的脚本，并与对应的独立输出文件进行比较。

  注意，`{{...}}` 与 `{{...}shared output}` 等价。

(sec_testing_error_testing)=

### 错误条件测试

测试框架可以测试错误条件，而且建议这样做。由于 `SETERRQ()` 及相关函数生成的错误消息在不同系统上可能不同，测试时必须传入额外参数来统一错误处理方式：

```yaml
args: -petsc_ci_portable_error_output -error_output_stdout
```

这些参数具有以下效果：

- `-petsc_ci_portable_error_output`：从错误消息中去除系统或配置特定的信息。具体来说，这会：

  - 从回溯信息中移除除文件名以外的所有路径组成部分
  - 从回溯信息中移除行号和列号
  - 移除 PETSc 版本信息
  - 移除所使用的 `configure` 选项
  - 移除系统名称
  - 移除主机名
  - 移除日期

启用此选项后，除非某种配置不会触发该错误，否则错误消息在不同系统、不同运行以及不同 PETSc 配置下都将保持一致。

此外，此选项还会在可能的情况下将错误处理器的默认行为改为**正常退出**。对于单进程运行，程序会返回退出码 `0` 并调用 `MPI_Finalize()`，而不是调用 `MPI_Abort()`。对于多进程测试，如果错误发生在 `PETSC_COMM_SELF` 上，则调用 `MPI_Abort()`；否则调用 `MPI_Finalize()`。

- `-error_output_stdout`：强制 `SETERRQ()` 及相关函数将错误消息输出到 `stdout`，而不是 `stderr`。虽然也可以将输出重定向到 `stderr`，并在 `filter:` 下使用 `Error:` 子指令进行筛选，但这种方式在高负载时似乎不稳定，尤其是在 CI 环境中。

同时使用这两个选项后，就可以通过常规的 `output:` 机制比较预期错误输出和实际错误输出。

如果要编写可能不可移植的 ASCII 输出，并希望启用 `-petsc_ci_portable_error_output` 时跳过这部分输出，可以用类似下面的代码将其包围起来：

```
if (!PetscCIEnabledPortableErrorOutput)
```

这样，CI 测试框架运行时就不会输出这部分内容。

### 测试块示例

最简单的测试块如下：

```yaml
/*TEST
  test:
TEST*/
```

如果此测试块位于 `src/a/b/examples/tutorials/ex1.c` 中，就会创建名为 `a_b_tutorials-ex1` 的测试。该测试使用一个进程，不带任何参数，并通过 diff 将生成的输出与 `src/a/b/examples/tutorials/output/ex1.out` 进行比较。

对于 Fortran，等效写法为

```fortran
!/*TEST
!  test:
!TEST*/
```

下面是一个更完整的示例，仅列出 `/*TEST` 与 `TEST*/` 之间的内容：

```yaml
test:
test:
  suffix: 1
  nsize: 2
  args: -t 2 -pc_type jacobi -ksp_monitor -ksp_type gmres
  args: -ksp_orthogonalization_cgs_refinement_type refine_always -s2_ksp_type bcgs
  args: -s2_pc_type jacobi -s2_ksp_monitor
  requires: x
```

假设此测试块位于 `src/a/b/examples/tutorials/ex1.c` 中，就会创建两个测试：`a_b_tutorials-ex1` 和 `a_b_tutorials-ex1_1`。

下面的示例展示了如何针对同一个输出文件测试不同的参数组合：

```yaml
testset:
  suffix: 19
  requires: datafilespath
  args: -f0 ${DATAFILESPATH}/matrices/poisson1
  args: -ksp_type cg -pc_type icc -pc_factor_levels 2
  test:
  test:
    args: -mat_type seqsbaij
```

假设此测试块位于 `ex10.c` 中，`runex10_19.sh` 中将包含两次 mpiexec/diff 调用。

下面是一个类似的示例，但不同的参数组合会产生不同的输出：

```yaml
testset:
  requires: datafilespath
  args: -f0 ${DATAFILESPATH}/matrices/medium
  args: -ksp_type bicg
  test:
    suffix: 4
    args: -pc_type lu
  test:
    suffix: 5
```

假设此测试块位于 `ex10.c` 中，就会创建两个 shell 脚本：`runex10_4.sh` 和 `runex10_5.sh`。

下面是一个使用 `for` 循环的示例：

```yaml
testset:
  suffix: 1
  args: -f ${DATAFILESPATH}/matrices/small -mat_type aij
  requires: datafilespath
testset:
  suffix: 2
  output_file: output/ex138_1.out
  args: -f ${DATAFILESPATH}/matrices/small
  args: -mat_type baij -matload_block_size {{2 3}shared output}
  requires: datafilespath
```

在此示例中，`ex138_2` 会以两组不同的参数运行两次；两次运行的输出都与同一个文件进行比较。

下面的示例展示了如何使用层次化的测试规范。

```yaml
testset:
  suffix:2
  output_file: output/ex138_1.out
  args: -f ${DATAFILESPATH}/matrices/small -mat_type baij
  test:
    args: -matload_block_size 2
  test:
    args: -matload_block_size 3
```

这在功能上等同于上面的 `for` 循环。

下面是一个更复杂的 `for` 循环示例：

```yaml
testset:
  suffix: 19
  requires: datafilespath
  args: -f0 ${DATAFILESPATH}/matrices/poisson1
  args: -ksp_type cg -pc_type icc
  args: -pc_factor_levels {{0 2 4}separate output}
  test:
  test:
    args: -mat_type seqsbaij
```

如果该测试块位于 `ex10.c` 中，则会生成以下 shell 脚本：

- `runex10_19_pc_factor_levels-0.sh`
- `runex10_19_pc_factor_levels-2.sh`
- `runex10_19_pc_factor_levels-4.sh`

每个 shell 脚本都会运行两次。

### 构建语言选项

可以使用 `build:` 块指定与源文件编译相关的要求。其语言格式如下：

- **requires:**（*可选*；*默认值：* `""`）

  - 可填写与运行时相同的要求（例如 `requires: fftw`），也可指定以下类型相关要求：

    1. 精度：`single`、`double`、`quad`、`int32`
    2. 标量类型：`complex` 或 `!complex`

  - 还可使用 `TODO` 跳过此文件的构建，同时将其保留在源代码树中。

- **depends:**（*可选*；*默认：* `""`）

  - 列出编译此文件所需的依赖项

仅针对实数构建的典型示例如下：

```
/*TEST
  build:
    requires: !complex
  test:
TEST*/
```

## 运行测试

运行测试的 make 规则定义在 PETSc 根目录下的 `gmakefile.test` 中。根目录中的 `GNUmakefile` 或 `makefile`（取决于所用的 make 实现）可通过以下命令调用这些规则：

```console
$ make test
```

使用以下命令列出测试选项：

```console
$ make help-test
```

### 查找运行中失败的测试

测试框架会报告失败的测试，但你可能没有保存输出，或者运行时没有显示完整的错误信息。要检查这些错误，最好的方法是运行以下命令：

```console
$ $EDITOR $PETSC_DIR/$PETSC_ARCH/tests/test*err.log
```

此方法也适用于 PETSc 持续集成（CI）流水线作业。作业失败时，可在右侧的 `artifacts download` 标签页下载日志文件：

:::{figure} /images/developers/test-artifacts.png
:alt: Gitlab 上的测试工件

可从 GitLab 下载测试工件。
:::

要查看最近一次运行中所有失败的测试，还可以运行以下命令：

```console
$ make print-test test-fail=1
```

要按列输出测试列表：

```console
$ make print-test test-fail=1 | tr ' ' '\n' | sort
```

一旦知道哪些测试失败，接下来的问题就是如何调试它们。

### 调试工作流简介

这里介绍两种使用测试框架进行开发的工作流程，随后说明如何使用测试描述语言添加新测试。在介绍工作流程之前，先来看测试框架的输出，以及这些输出如何对应到 makefile 目标和 shell 脚本。

考虑运行 PETSc 测试系统时的这一行：

```
TEST arch-ci-linux-uni-pkgs/tests/counts/vec_is_sf_tests-ex1_basic_1.counts
```

字符串 `vec_is_sf_tests-ex1_basic_1` 给出以下信息：

- 测试源文件位于 `$PETSC_DIR/src/vec/is/sf/tests/ex1.c`
- *测试* 的 makefile 目标是 `vec_is_sf_tests-ex1_basic_1`
- *可执行文件* 的 makefile 目标是 `$PETSC_ARCH/tests/vec/is/sf/tests/ex1`
- 运行测试的 shell 脚本位于 `$PETSC_DIR/$PETSC_ARCH/tests/vec/is/sf/tests/runex1_basic_1.sh`

假设你要在开发过程中调试单个测试，可以采用两种基本方式：一是在测试目录中直接运行 shell 脚本，二是在顶层目录中使用 gmakefile.test。下面分别介绍这两种工作流程。

### 使用生成的 shell 脚本调试测试

首先，查看工作目录和脚本的选项：

```console
$ cd $PETSC_ARCH/tests/vec/is/sf/tests
$ ./runex1_basic_1.sh -h
Usage: ./runex1_basic_1.sh [options]

OPTIONS
  -a <args> ......... Override default arguments
  -c ................ Cleanup (remove generated files)
  -C ................ Compile
  -d ................ Launch in debugger
  -e <args> ......... Add extra arguments to default
  -f ................ force attempt to run test that would otherwise be skipped
  -h ................ help: print this message
  -n <integer> ...... Override the number of processors to use
  -j ................ Pass -j to petscdiff (just use diff)
  -J <arg> .......... Pass -J to petscdiff (just use diff with arg)
  -m ................ Update results using petscdiff
  -M ................ Update alt files using petscdiff
  -o <arg> .......... Output format: 'interactive', 'err_only'
  -p ................ Print command: Print first command and exit
  -t ................ Override the default timeout (default=60 sec)
  -U ................ run cUda-memcheck
  -V ................ run Valgrind
  -v ................ Verbose: Print commands
```

我们将使用 `-C`、`-V` 和 `-p` 参数。

基本工作流程大致类似于：

```console
$ <edit>
$ runex1_basic_1.sh -C
$ <edit>
$ ...
$ runex1_basic_1.sh -m # If need to update results
$ ...
$ runex1_basic_1.sh -V # Make sure valgrind clean
$ cd $PETSC_DIR
$ git commit -a
```

对于涉及循环的测试，完整运行测试有时会很耗时。这种情况下，可以使用 `-p` 参数只打印第一条命令。打印出的命令适合从 `$PETSC_DIR` 目录运行，也可以稍作修改后在测试目录中执行：

```console
$ runex1_basic_1.sh -p
```

### 使用 gmakefile.test 调试 PETSc 测试

首先回顾如何查找选项的帮助：

```console
$ make help-test
Test usage:
   /usr/bin/gmake --no-print-directory test <options>

Options:
  NO_RM=1           Do not remove the executables after running
  REPLACE=1         Replace the output in PETSC_DIR source tree (-m to test scripts)
  OUTPUT=1          Show only the errors on stdout
  ALT=1             Replace 'alt' output in PETSC_DIR source tree (-M to test scripts)
  DIFF_NUMBERS=1    Diff the numbers in the output (-j to test scripts and petscdiff)
  CUDAMEMCHECK=1    Execute the tests using CUDA "compute-sanitizer --tool memcheck" (-U to test scripts)
                    Use PETSC_CUDAMEMCHECK_COMMAND to change the executable to run and
                    PETSC_CUDAMEMCHECK_ARGS to change the arguments (note: both
                    cuda-memcheck and compute-sanitizer are supported)
  VALGRIND=1        Execute the tests using valgrind (-V to test scripts)
  DEBUG=1           Launch tests in the debugger (-d to the scripts)
  NP=<num proc>     Set a number of processors to pass to scripts.
  FORCE=1           Force SKIP or TODO tests to run
  PRINTONLY=1       Print the command, but do not run.  For loops print first command
  TIMEOUT=<time>    Test timeout limit in seconds (default in config/petsc_harness.sh)
  TESTDIR='tests'   Subdirectory where tests are run ($PETSC_DIR/$PETSC_ARCH
                    or /
                    or /share/petsc/examples/)
  TESTBASE='tests'   Subdirectory where tests are run ($PETSC_DIR/$PETSC_ARCH)
  OPTIONS='<args>'  Override options to scripts (-a to test scripts)
  EXTRA_OPTIONS='<args>'  Add options to scripts (-e to test scripts)

macOS 专用选项：
  MACOS_FIREWALL=1  将每个构建好的测试添加到 macOS 防火墙列表，以免弹出提示。配置时使用 --with-macos-firewall-rules 可将此项设为默认值

可以通过多种方式搜索测试：
  常规搜索（使用 config/query_tests.py）：
    /usr/bin/gmake --no-print-directory test search='sys*ex2*'
  也可以使用快捷选项 s：
    /usr/bin/gmake --no-print-directory test s='sys*ex2*'
  还可以指定文件目录的完整路径：
    /usr/bin/gmake --no-print-directory test s='src/sys/tests/'
  或指定文件：
    /usr/bin/gmake --no-print-directory test s='src/sys/tests/ex1.c'

  若要搜索原始测试定义中的字段：
    /usr/bin/gmake --no-print-directory test query='requires' queryval='*MPI_PROCESS_SHARED_MEMORY*'
  也可以使用快捷选项 q 和 qv：
    /usr/bin/gmake --no-print-directory test q='requires' qv='*MPI_PROCESS_SHARED_MEMORY*'
  若要筛选其他搜索的结果，请使用 searchin：
    /usr/bin/gmake --no-print-directory test s='src/sys/tests/' searchin='*options*'

  若要重新运行上次失败的测试：
    /usr/bin/gmake --no-print-directory test test-fail='1'

  查看与指定模式匹配的目标（有助于选择特定目标）：
    /usr/bin/gmake --no-print-directory print-test search=sys*

  要构建可执行文件，请提供其完整路径：
    /usr/bin/gmake --no-print-directory ${PETSC_ARCH}/tests/sys/tests/ex1
  或使用 NO_RM=1 构建测试
```

编译并运行测试：

```console
$ make test search=vec_is_sf_tests-ex1_basic_1
```

这可以作为基本工作流程。不过，在日常编译和编辑过程中，通过搜索来运行整个测试框架可能不太方便。因此，可以先获取要执行的命令：

```console
$ make vec_is_sf_tests-ex1_basic_1 PRINTONLY=1
<copy command>
<edit>
$ make $PETSC_ARCH/tests/vec/is/sf/tests/ex1
$ mpiexec -n 1 $PETSC_ARCH/tests/vec/is/sf/tests/ex1
...
$ cd $PETSC_DIR
$ git commit -a
```

### 高级搜索

构造搜索条件时，建议使用 `print-test` 而不是 `test`，以确认结果符合预期。

以下三个参数最常用，也最值得优先使用：

- `search`（或 `s`）

  - 按测试目标名称搜索（见上文）

  - 使用常见的 glob 语法（类似 Unix `ls` 命令所用的模式）。例如：

    ```console
    $ make print-test search='vec_is*ex1*basic*1'
    ```

    等价于：

    ```console
    $ make print-test s='vec_is*ex1*basic*1'
    ```

  - 也可以指定文件或目录的完整路径。示例：

    ```console
    $ make print-test s='src/vec/is/tests/ex1.c'
    ```

    ```console
    $ make print-test s='src/dm/impls/plex/tests/'
    ```

    ```console
    $ make print-test s='src/dm/impls/plex/tests/ex1.c'
    ```

- `query` 和 `queryval`（或简写为 `q` 和 `qv`）

  - `query` 指定测试框架中的字段名，`queryval` 指定字段值。示例：

    ```console
    $ make print-test query='suffix' queryval='basic_1'
    ```

  - 此参数会调用 `config/query_tests.py` 查询测试。更多信息请参见 `config/query_tests.py --help`。

  - 具体用法见下文；该参数支持多种查询方式。

- `searchin`（或 `i`）

  - 对前述搜索结果进行筛选。示例：

    ```console
    $ make print-test s='src/dm/impls/plex/tests/ex1.c' i='*refine_overlap_2d*'
    ```

仍可使用 GNU make 内置的正则表达式搜索功能，不过大多数开发者可能更倾向于使用上述方法。

- `gmakesearch`

  - 使用 GNU make 自带的筛选功能。

  - 搜索速度快，但需要熟悉 GNU make 的模式语法：它使用 `%`，而不是 `*`。

  - 功能有限（例如，不能在模式中使用两个 `%`）。

  - 示例：

    ```console
    $ make test gmakesearch='vec_is%ex1_basic_1'
    ```

- `gmakesearchin`

  - 使用 GNU make 自带的筛选功能，在前一次搜索结果中继续筛选。示例：

    ```console
    $ make test gmakesearch='vec_is%1' gmakesearchin='basic'
    ```

### 基于查询的搜索

通过 `make test` 或 `make print-test` 查询时，只会搜索为当前活动的 `PETSC_ARCH` 生成的测试；所需功能不可用的测试不会出现在结果中。若要查询源代码中定义的所有测试，请运行：

```console
$ ./config/query_tests.py --use-source --petsc-dir="$PETSC_DIR" requires '*GPU_AWARE*'
```

源代码查询可能会返回当前配置下无法构建或运行的测试。glob 模式会匹配符合条件的各个字段值，并返回与这些字段值对应的测试的并集。

注意，值字段也支持 glob 风格的匹配：

```console
$ make print-test query='suffix' queryval='basic_1'
```

```console
$ make print-test query='requires' queryval='cuda'
```

```console
$ make print-test query='requires' queryval='defined(PETSC_HAVE_MPI_GPU_AWARE)'
```

```console
$ make print-test query='requires' queryval='*GPU_AWARE*'
```

按 `name` 字段查询，效果与上述搜索相同：

- 示例：

  ```console
  $ make print-test query='name' queryval='vec_is*ex1*basic*1'
  ```

- 还可与下文介绍的并集和交集查询组合使用

搜索参数并不容易。以下面的参数为例：

```none
args: -ksp_monitor -pc_type ml -ksp_max_it 3
```

提取出的搜索词为

```none
ksp_monitor, pc_type ml, ksp_max_it
```

某些项会被忽略：

- 数字会被忽略（参见上文的 `ksp_max_it`）；浮点数也一样。
- 循环：`args: -pc_fieldsplit_diag_use_amat {{0 1}}` 会提取出 `pc_fieldsplit_diag_use_amat` 作为搜索词。
- 输入文件：`-f *`

参数搜索示例：

```console
$ make print-test query='args' queryval='ksp_monitor'
```

```console
$ make print-test query='args' queryval='*monitor*'
```

```console
$ make print-test query='args' queryval='pc_type ml'
```

可在 `query` 字段中使用并集运算符（`,`）和交集运算符（`|`）组合多个查询，也可以分别使用替代写法 `%AND%` 和 `%OR%`。如果无法避免 shell 展开（可能不止一次），而展开过程可能会将 `|` 解释为管道符，则可使用这些替代写法。示例：

- 查找所有使用 `cuda` 的示例，以及所有使用 `hip` 的示例：

  ```console
  $ make print-test query='requires,requires' queryval='cuda,hip'
  # equivalently
  $ make print-test query='requires%AND%requires' queryval='cuda%AND%hip'
  ```

- 查找同时需要 triangle 和 ctetgen 的示例（测试集的交集）

  ```console
  $ make print-test query='requires|requires' queryval='ctetgen,triangle'
  # equivalently
  $ make print-test query='requires%OR%requires' queryval='ctetgen%AND%triangle'
  ```

- 查找需要 `ctetgen` 或 `triangle` 的测试：

  ```console
  $ make print-test query='requires,requires' queryval='ctetgen,triangle'
  # equivalently
  $ make print-test query='requires%AND%requires' queryval='ctetgen%AND%triangle'
  ```

- 查找 `dm` 包中使用 `cuda` 的示例：

  ```console
  $ make print-test query='requires|name' queryval='cuda,dm*'
  # equivalently
  $ make print-test query='requires%OR%name' queryval='cuda%AND%dm*'
  ```

下面通过一个例子说明并集和交集运算符的用法：

```console
$ make print-test query='requires' queryval='ctetgen' | tr ' ' '\n' | wc -l
170
$ make print-test query='requires' queryval='triangle' | tr ' ' '\n' | wc -l
330
$ make print-test query='requires,requires' queryval='ctetgen,triangle' | tr ' ' '\n' | wc -l
478
$ make print-test query='requires|requires' queryval='ctetgen,triangle' | tr ' ' '\n' | wc -l
22
```

只运行 ctetgen 或 triangle 测试时，共有 500 个测试。其中 22 个测试同时满足这两个条件，并集共包含 478 个测试。

并集和交集运算符的分组方式是固定的。因此，下面的字符串参数

```none
query='requires,requires|args' queryval='cuda,hip,*log*'
# equivalently
query='requires%AND%requires%OR%args' queryval='cuda%AND%hip%AND%*log*'
```

其含义是

```none
requires:cuda && (requires:hip || args:*log*)
```

这可能并非预期结果。

`query/queryval` 也支持否定运算符（`!`，或其替代写法 `%NEG%`），但用法有限制：否定只会匹配包含相应字段的测试。例如，下面的参数

```console
query=requires queryval='!cuda'
# equivalently
query=requires queryval='%NEG%cuda'
```

只有测试中明确包含以下内容时才会匹配：

```
requires: !cuda
```

因此，它不会匹配所有未要求使用 cuda 的测试。

### 调试 for 循环

较难处理的问题之一，是如何调试 for 循环，尤其是部分参数组合会导致代码崩溃时。默认的命名方式未必能让人看出具体的参数组合。

例如：

```console
$ make test s='src/ksp/ksp/tests/ex9.c' i='*1'
Using MAKEFLAGS: i=*1 s=src/ksp/ksp/tests/ex9.c
        TEST arch-osx-pkgs-opt-new/tests/counts/ksp_ksp_tests-ex9_1.counts
 ok ksp_ksp_tests-ex9_1+pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_type-additive
 not ok diff-ksp_ksp_tests-ex9_1+pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_type-additive
 ok ksp_ksp_tests-ex9_1+pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_type-multiplicative
 ...
```

此时可以启用详细输出选项 `V=1`（使用 shell 脚本工作流时则加 `-v`），让程序显示执行的命令：

```console
$ make test s='src/ksp/ksp/tests/ex9.c' i='*1' V=1
Using MAKEFLAGS: V=1 i=*1 s=src/ksp/ksp/tests/ex9.c
arch-osx-pkgs-opt-new/tests/ksp/ksp/tests/runex9_1.sh  -v
 ok ksp_ksp_tests-ex9_1+pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_type-additive # mpiexec  -n 1 ../ex9 -ksp_converged_reason -ksp_error_if_not_converged  -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_type additive > ex9_1.tmp 2> runex9_1.err
...
```

输出仍可能难以阅读，也不容易找到所需内容。可以利用 `not ok` 标记筛选失败项，再利用 `#` 分隔标记与命令这一点：

```console
$ make test s='src/ksp/ksp/tests/ex9.c' i='*1' v=1 | grep 'not ok' | cut -d# -f2
mpiexec  -n 1 ../ex9 -ksp_converged_reason -ksp_error_if_not_converged  -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_type multiplicative > ex9_1.tmp 2> runex9_1.err
```

## PETSc 测试框架

PETSc 测试框架有三个目标：

1. 提供其他测试工具所需的标准输出
2. 尽可能轻量，并能轻松融入 PETSc 构建流程
3. 提供所有测试的信息，包括因不满足配置要求而未构建或未运行的测试。

了解测试框架之前，应先了解报告和日志记录方面的要求。

### 测试解析

添加或修改 `/*TEST ... TEST*/` 块后，请运行以下命令测试解析结果：

```console
$ ./config/testparse.py --test_file=path/to/example.c --verbosity=1
```

该命令会打印解析出的测试信息。请检查输出中是否有缺失或不正确的字段。`config/gmakegentest.py` 生成测试框架时会使用此解析器。

## 测试输出标准：TAP

PETSc 测试系统旨在遵循 [Test Anything Protocol (TAP)](https://testanything.org/tap-specification.html)。

TAP 是一种简单的标准，旨在让测试工具能够轻松协同工作。已有一些库可用于处理 TAP 输出，例如 Git 团队使用的 sharness。不过，PETSc 测试和 TAP 规范都很简单，因此我们采用了自己的轻量测试框架：每个测试文件都会引入同一个 shell 脚本 `$PETSC_DIR/config/petsc_harness.sh`。

下面是一个测试输入示例：

```yaml
test:
  suffix: 2
  output_file: output/ex138.out
  args: -f ${DATAFILESPATH}/matrices/small -mat_type {{aij baij sbaij}} -matload_block_size {{2 3}}
  requires: datafilespath
```

该测试的输出示例如下：

```
ok 1 In mat...tests: "./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type aij -matload_block_size 2"
ok 2 In mat...tests: "Diff of ./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type aij -matload_block_size 2"
ok 3 In mat...tests: "./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type aij -matload_block_size 3"
ok 4 In mat...tests: "Diff of ./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type aij -matload_block_size 3"
ok 5 In mat...tests: "./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type baij -matload_block_size 2"
ok 6 In mat...tests: "Diff of ./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type baij -matload_block_size 2"
...

ok 11 In mat...tests: "./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type saij -matload_block_size 2"
ok 12 In mat...tests: "Diff of ./ex138 -f ${DATAFILESPATH}/matrices/small -mat_type aij -matload_block_size 2"
```

## 测试框架实现

TAP 合规性要求主要由 shell 脚本实现，因此下面重点介绍这些脚本。

下面是一个 shell 脚本示例。

```sh
#!/bin/sh
. petsc_harness.sh

petsc_testrun './ex1' ex1.tmp ex1.err ex1 ''
petsc_testrun 'diff ex1.tmp output/ex1.out' diff-ex1.tmp diff-ex1.err diff-ex1 ''

petsc_testend
```

`petsc_harness.sh` 是一个小型 shell 脚本，提供 `petsc_testrun` 和 `petsc_testend` 两个函数，用于记录日志和生成测试报告。

以下是测试框架输出的部分示例。

```none
ok 1 ./ex1
ok 2 diff ex1.tmp output/ex1.out
not ok 4 ./ex2
#   ex2: Error: cannot read file
not ok 5 diff ex2.tmp output/ex2.out
ok 7 ./ex3 -f /matrices/small -mat_type aij -matload_block_size 2
ok 8 diff ex3.tmp output/ex3.out
ok 9 ./ex3 -f /matrices/small -mat_type aij -matload_block_size 3
ok 10 diff ex3.tmp output/ex3.out
ok 11 ./ex3 -f /matrices/small -mat_type baij -matload_block_size 2
ok 12 diff ex3.tmp output/ex3.out
ok 13 ./ex3 -f /matrices/small -mat_type baij -matload_block_size 3
ok 14 diff ex3.tmp output/ex3.out
ok 15 ./ex3 -f /matrices/small -mat_type sbaij -matload_block_size 2
ok 16 diff ex3.tmp output/ex3.out
ok 17 ./ex3 -f /matrices/small -mat_type sbaij -matload_block_size 3
ok 18 diff ex3.tmp output/ex3.out
# FAILED   4 5
# failed 2/16 tests; 87.500% ok
```

开发者可以修改 `$PETSC_DIR/config/example_template.py`，调整写入文件的内容。

要修改测试框架本身，可以编辑 `$PETSC_DIR/config/petsc_harness.sh`。

### 补充提示

如果只需重新生成报告，请运行：

```console
$ config/report_tests.py
```

要查看所有可用选项，请运行：

```console
$ config/report_tests.py -h
```

要查看耗时最长的五个测试的详细计时信息，请运行：

```console
$ config/report_tests.py -t 5
```
