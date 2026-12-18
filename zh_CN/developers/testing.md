(test_harness)=

# PETSc测试系统

PETSc测试系统包括：

- 教程和测试源文件底部的格式化注释，描述要运行的测试。
- *测试生成器*（`config/gmakegentest.py`）解析教程和测试源文件并生成 makefile 和 shell 脚本。它由 make 系统自动运行，很少直接运行。
- *PETSc 测试框架*由 makefile 和 shell 脚本组成，用于运行可执行文件，并提供多种日志记录和报告功能。

使用该测试框架的详细信息见 {ref}`user's manual <sec_runningtests>`。测试系统由 {any}`pipelines` 使用。

## PETSc 测试描述语言

PETSc 测试和教程在其源文件末尾包含一种简单的语言，用于描述运行与该文件编译关联的可执行文件所需的测试和子测试。文件的一般骨架如下：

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

在我们的语言中，一个*测试*与以下内容关联：

- 单个 shell 脚本

- 单个 makefile

- 一个表示*预期结果*的输出文件。单个测试也可以有多个输出文件——尽管这不常见。

- 两个或更多命令测试，通常包括：

  - 一个或多个运行可执行文件的 `mpiexec` 测试
  - 一个或多个将输出与预期结果进行比较的 `diff` 测试

我们的语言还支持 *testset*，它可以指定一个全新的测试，也可以在单个测试中指定多个可执行文件/差异比较测试。核心的可执行文件/差异比较测试组合大致如下：

```console
$ mpiexec -n 1 ../ex1 1> ex1.tmp 2> ex1.err
$ diff ex1.tmp output/ex1.out 1> diff-ex1.tmp 2> diff-ex1.err
```

在实际使用中，我们希望测试框架执行各种日志记录和计数；这些将在下文进一步说明。输入语言支持简单而灵活的测试控制。

(test_harness_data)=

### 某些测试所需的数据文件

有些测试所需的矩阵或网格对于主 PETSc Git 仓库来说过大。仓库 [datafiles](https://gitlab.com/petsc/datafiles) 包含测试套件所需的全部测试文件。要运行这些测试，必须先克隆 datafiles 仓库，然后设置环境变量 `DATAFILESPATH`。对于这些测试，应指定 `requires: datafilespath`。

### 运行时语言选项

在每个测试文件的末尾，会插入一个带标记的注释块来描述要运行的测试。测试的各元素由一组受支持的关键字来设置。

该语言的目标是：

- 尽可能精简，最简单的测试只需一个关键字；
- 不依赖于文件名，从而可以在不重写测试的情况下重命名文件；以及
- 直观。

为了实现第二个目标，文件名的 *basestring* 被定义为不带扩展名的文件名；例如，如果文件名为 `ex1.c`，则 `basestring=ex1`。

基于以上背景，这些关键字如下。

- **testset** 或 **test**：（*必需*）

  - 在顶层必须指定单个测试或测试集。所有其他关键字都是该关键字的子项。

- **suffix**：（*可选*；*默认：* `suffix=""`）

  - 如果后缀设置为空字符串，则测试名称由 `testname = basestring` 给出；否则由 `testname = basestring + "_" + suffix` 给出。
  - 这只能为顶层测试节点指定。

- **output_file**：（*可选*；*默认：* `output_file = "output/" + testname + ".out"`）

  - 一个包含*测试运行的预期输出*的参考文件，测试运行的输出将与之比较（使用 difftool）。
  - 该文件相对于源文件的源目录描述，并且应位于 `output` 子目录中（例如 `output/ex1.out`）。

- **nsize**：（*可选*；*默认：* `nsize=1`）

  - 该整数传递给 mpiexec，即 `mpiexec -n nsize`

- **args**：（*可选*；*默认：* `""`）

  - 这些参数传递给可执行文件。

- **diff_args**：（*可选*；*默认：* `""`）

  - 这些参数传递给测试的差异比较部分所使用的 `lib/petsc/bin/petscdiff` 脚本。例如，`-j` 可启用浮点数测试。

- **TODO**：（*可选*；*默认：* `False`）

  - 将此布尔值设置为 True 会使该测试出现在测试框架中，但按照 TAP 标准仅报告 TODO。可选地提供一个字符串，说明其为何为 TODO。
  - 将生成一个运行脚本，并且可以轻松地手动修改以运行。

- **filter**：（*可选*；*默认：* `""`）

  - 有时只希望将输出的一部分与预期结果进行比对。如果使用此关键字，它会筛选可执行文件的输出，以便与 `output_file` 进行比较。
  - 其值是要运行的命令，例如 `grep foo` 或 `sort -nr`。
  - **注意：不推荐使用这种测试错误输出的方法。请改为参阅** {ref}`testing errors <sec_testing_error_testing>` **一节。** 如果 filter 以 `Error:` 开头，则假定该测试正在测试 `stderr` 输出，并会设置错误代码和输出以供测试。

- **filter_output**：（*可选*；*默认：* `""`）

  - 有时筛选输出文件有助于实现测试标准化。例如，为了处理并行输出相关的问题，测试示例的输出和输出文件都需要排序（因为 sort 在不同机器上产生的输出并不相同）。此功能的工作方式与 filter 相同。

- **localrunfiles**：（*可选*；*默认：* `""`）

  - 有些测试需要源代码树中维护的运行时文件。此列表（以空格分隔）中的文件将被复制到测试目录，以便可执行文件能够找到它们。如果列出的是目录而不是文件，则会复制整个目录（目前仅限于单个目录）。
  - 复制操作由测试生成器完成，而不是通过创建 makefile 依赖项来完成。

- **temporaries**：（*可选*；*默认：* `""`）

  - 有些测试会生成临时文件，供 filter 读取并与预期结果进行比较。此列表（以空格分隔）中的文件将在测试运行前被清除，以确保不会读取过期的临时文件。

- **requires**：（*可选*；*默认：* `""`）

  - 这是以空格分隔的运行要求列表（不是构建要求；请参阅下面的“构建要求”）。
  - 一般而言，该语言对 `and` 和 `not` 构造的支持是通过 `! => not` 和 `, => and` 实现的。
  - MPIUNI 应当适用于所有 -n 1 示例，因此不必出现在需求列表中。
  - 一些测试需要环境变量 `DATAFILESPATH` 所给目录中的矩阵或网格。对于这些测试，会指定 `requires: datafilespath`。参见 {any}`test harness data<test_harness_data>`
  - 包和功能要求检查对应的 `PETSC_HAVE_*` 定义；例如，`requires: mpi_gpu_aware` 检查 `PETSC_HAVE_MPI_GPU_AWARE`，`requires: superlu_dist` 检查外部包。例外是 `requires: complex` 和 `requires: debug`，它们检查 `PETSC_USE_COMPLEX` 和 `PETSC_USE_DEBUG`，以及 `requires: fortran`，它检查 `PETSC_USE_FORTRAN_BINDINGS`，例如对于调用 Fortran 代码的 C 测试。
  - 包版本可以使用在 `petscpkg_version.h` 中生成的比较宏来检查，例如 `requires: superlu_dist superlu_dist_version_ge(9,0,0)`。名称不区分大小写，并且可以包含完整的 `PETSC_PKG_` 前缀，因此 `PETSC_PKG_SUPERLU_DIST_VERSION_GE(9,0,0)` 是等价的。支持比较 `eq`、`lt`、`le`、`gt` 和 `ge`，也支持使用 `!` 进行否定。不要在宏调用内放置空格。
  - `defined(...)` 语法检查来自 `petscconf.h` 的精确变量，例如 `defined(PETSC_USE_INFO)`。

- **timeoutfactor**：（*可选*；*默认：* `"1"`）

  - 该参数允许你延长单个测试的默认超时时间，使新的超时时间为 `timeout=(default timeout) x (timeoutfactor)`。
  - 测试运行时间有上限，该上限显示在 `"config/petsc_harness.sh"` 的顶部；将 `TIMEOUT` 参数传递给 `gmakefile` 即可覆盖该上限。

- **env**：（*可选*；*默认：* `env=""`）

  - 允许你为测试设置环境变量。值会原样复制到运行脚本中，并在所有其他变量之前定义并导出。

  - 在 `env:` 块中定义的变量由运行 runscript 的 shell 展开和处理。除了将行拆分为单独的声明外，不会进行其他预处理。这意味着任何特殊字符的转义都必须在 `TEST` 块的文本中完成。

  - 允许多次定义 `env:` 关键字。后续声明会追加到之前的声明列表。多个环境变量也可以在同一 `env:` 块中定义，即给定一个具有以下规格的测试 `ex1.c`：

    ```yaml
    test:
      env: FOO=1 BAR=1

    # equivalently
    test:
      env: FOO=1
      env: BAR=1
    ```

    results in

    ```console
    $ export FOO=1; export BAR=1; ./ex1
    ```

  - 在 `env:` 块中定义的变量由运行脚本按照其在 `TEST` 块中定义的顺序求值。因此，后面的变量可以引用前面已定义的变量：

    ```yaml
    test:
      env: FOO='hello' BAR=${FOO}
    ```

    results in

    ```console
    $ export FOO='hello'; export BAR=${FOO}; ./ex1
    # expanded by shell to
    $ export FOO='hello'; export BAR='hello'; ./ex1
    ```

    Note this also implies that

    ```yaml
    test:
      env: FOO=1 FOO=0
    ```

    results in

    ```console
    $ export FOO=1; export FOO=0; ./ex1
    ```

### 其他规格说明

除上述关键字外，还支持其他语言特性。

- **for 循环**：指定 `{{list of values}}` 将生成一个循环，遍历所包含的以空格分隔的值列表。`nsize` 和 `args` 中支持此功能。例如，

  ```
  nsize: {{1 2 4}}
  args: -matload_block_size {{2 3}shared output}
  ```

  这里假定每个 `-matload_block_size` 值的输出都相同，因此只需要一个输出文件。

  如果循环导致每次迭代产生不同的输出，则需要使用 `separate output`：

  ```
  args: -matload_block_size {{2 3}separate output}
  ```

  在这种情况下，每个循环值都会生成一个单独的脚本，并使用单独的输出文件进行比较。

  注意，`{{...}}` 等价于 `{{...}shared output}`。

(sec_testing_error_testing)=

### 测试错误和异常代码

可以在测试框架中测试错误条件（并且鼓励这样做！）。由于 `SETERRQ()` 及相关函数产生的错误消息在不同系统之间不可移植，因此必须向测试传递额外的参数来修改错误处理方式，具体如下：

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

  使用此选项后，错误消息在不同系统、不同运行和不同 PETSc 配置下将保持一致（当然，不触发该错误的配置除外）。

  此外，此选项还会将错误处理器的默认行为改为在可能时**优雅地**退出。对于单进程运行，这意味着返回退出码 `0` 并调用 `MPI_Finalize()`，而不是 `MPI_Abort()`。多进程测试会调用 `MPI_Abort()` 以处理在 `PETSC_COMM_SELF` 上引发的错误，否则将调用 `MPI_Finalize()`。

- `-error_output_stdout`：强制 `SETERRQ()` 及相关函数将错误消息输出到 `stdout`，而不是 `stderr`。尽管使用 `stderr`（同时配合 `Error:` 子指令，该子指令位于 `filter:` 下）也可以工作，但在高负载下似乎不稳定，尤其是在 CI 中。

同时使用这两个选项，就可以使用常规的 `output:` 机制来比较预期错误输出和实际错误输出。

当编写可能不可移植的 ASCII 输出，并希望 `-petsc_ci_portable_error_output` 使该输出被跳过时，可以用类似下面的代码将该输出包围起来：

```
if (!PetscCIEnabledPortableErrorOutput)
```

以便在 CI 测试框架运行时阻止其输出。

### 测试块示例

以下是最简单的测试块：

```yaml
/*TEST
  test:
TEST*/
```

如果此块位于 `src/a/b/examples/tutorials/ex1.c` 中，它将创建 `a_b_tutorials-ex1` 测试，该测试只需要一个进程、不带参数，并将生成的输出与 `src/a/b/examples/tutorials/output/ex1.out` 进行 diff 比较。

对于 Fortran，等效写法为

```fortran
!/*TEST
!  test:
!TEST*/
```

一个更完整的示例，仅显示 `/*TEST` 和 `TEST*/` 之间的行：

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

这会创建两个测试。假设这位于 `src/a/b/examples/tutorials/ex1.c` 中，则测试将是 `a_b_tutorials-ex1` 和 `a_b_tutorials-ex1_1`。

以下示例展示如何针对同一个输出文件测试参数排列：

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

假设这位于 `ex10.c` 中，则在 `runex10_19.sh` 中将有两次 mpiexec/diff 调用。

这是一个类似的示例，但参数排列会产生不同的输出：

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

假设这位于 `ex10.c` 中，则将创建两个 shell 脚本：`runex10_4.sh` 和 `runex10_5.sh`。

使用 for 循环的示例如下：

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

在此示例中，`ex138_2` 将使用两个不同的参数调用 `runex138_2.sh` 两次，但两者都会与同一个文件进行 diff 比较。

以下示例展示了测试规范的层次结构。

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

这在功能上等同于上面显示的 for 循环。

这是一个使用 for 循环的更复杂示例：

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

如果这位于 `ex10.c` 中，则生成的 shell 脚本将是

- `runex10_19_pc_factor_levels-0.sh`
- `runex10_19_pc_factor_levels-2.sh`
- `runex10_19_pc_factor_levels-4.sh`

每个 shell 脚本都会被调用两次。

### 构建语言选项

您可以使用 `build:` 块指定与源文件编译相关的问题。其语言格式如下。

- **requires:**（*可选*；*默认：* `""`）

  - 与运行时要求相同（例如，可包含 `requires: fftw`），但还包含与类型相关的要求：

    1. 精度类型：`single`、`double`、`quad`、`int32`
    2. 标量类型：`complex`（以及 `!complex`）

  - 此外，`TODO` 可用于跳过对此文件的构建，同时仍将其保留在源代码树中。

- **depends:**（*可选*；*默认：* `""`）

  - 列出编译该文件所需的任何依赖项

仅针对实数进行编译的典型示例为

```
/*TEST
  build:
    requires: !complex
  test:
TEST*/
```

## 运行测试

用于运行测试的 make 规则位于 PETSc 根目录下的 `gmakefile.test` 中。根目录中的 `GNUmakefile` 或 `makefile`（根据所用的 make 实现选择）通过如下命令提供对这些规则的访问：

```console
$ make test
```

使用以下命令列出测试选项：

```console
$ make help-test
```

### 确定某次运行中失败的作业

运行测试框架会显示哪些测试失败，但你可能没有记录输出，或者运行时未显示完整错误。检查这些错误的最佳方式是使用以下命令：

```console
$ $EDITOR $PETSC_DIR/$PETSC_ARCH/tests/test*err.log
```

此方法也可用于 PETSc 持续集成（CI）流水线作业。对于失败的作业，可以从右侧的 `artifacts download` 标签页下载日志文件：

:::{figure} /images/developers/test-artifacts.png
:alt: Gitlab 上的测试工件

测试工件可从 GitLab 下载。
:::

要查看上次运行中所有失败的测试列表，还可以运行以下命令：

```console
$ make print-test test-fail=1
```

要以列格式将其打印出来：

```console
$ make print-test test-fail=1 | tr ' ' '\n' | sort
```

一旦知道哪些测试失败，接下来的问题就是如何调试它们。

### 调试工作流简介

这里介绍两种使用测试框架进行开发的工作流程，然后说明用于添加新测试的语言。在描述工作流程之前，我们首先讨论测试框架的输出，以及它如何映射到 makefile 目标和 shell 脚本。

考虑运行 PETSc 测试系统时的这一行：

```
TEST arch-ci-linux-uni-pkgs/tests/counts/vec_is_sf_tests-ex1_basic_1.counts
```

字符串 `vec_is_sf_tests-ex1_basic_1` 给出以下信息：

- 生成测试的文件位于 `$PETSC_DIR/src/vec/is/sf/tests/ex1.c`
- *测试* 的 makefile 目标是 `vec_is_sf_tests-ex1_basic_1`
- *可执行文件* 的 makefile 目标是 `$PETSC_ARCH/tests/vec/is/sf/tests/ex1`
- 运行测试的 shell 脚本位于：`$PETSC_DIR/$PETSC_ARCH/tests/vec/is/sf/tests/runex1_basic_1.sh`

假设你想在开发过程中调试单个测试。有两种基本方法：1）直接在测试目录中使用 shell 脚本，或 2）从顶层目录使用 gmakefile.test。我们将介绍这两种工作流程。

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

我们将使用 `-C`、`-V` 和 `-p` 标志。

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

对于循环，运行整个测试有时可能会变得繁琐。在这种情况下，可以使用 `-p` 标志仅打印第一条命令。它会打印一条适合从 `$PETSC_DIR` 运行的命令，但很容易修改后在测试目录中执行：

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

Special options for macOS:
  MACOS_FIREWALL=1  Add each built test to the macOS firewall list to prevent popups. Configure --with-macos-firewall-rules to make this default

Tests can be generated by searching with multiple methods
  For general searching (using config/query_tests.py):
    /usr/bin/gmake --no-print-directory test search='sys*ex2*'
   or the shortcut using s
    /usr/bin/gmake --no-print-directory test s='sys*ex2*'
  You can also use the full path to a file directory
    /usr/bin/gmake --no-print-directory test s='src/sys/tests/'
   or a file
    /usr/bin/gmake --no-print-directory test s='src/sys/tests/ex1.c'

  To search for fields from the original test definitions:
    /usr/bin/gmake --no-print-directory test query='requires' queryval='*MPI_PROCESS_SHARED_MEMORY*'
   or the shortcut using q and qv
    /usr/bin/gmake --no-print-directory test q='requires' qv='*MPI_PROCESS_SHARED_MEMORY*'
  To filter results from other searches, use searchin
    /usr/bin/gmake --no-print-directory test s='src/sys/tests/' searchin='*options*'

  To re-run the last tests which failed:
    /usr/bin/gmake --no-print-directory test test-fail='1'

  To see which targets match a given pattern (useful for doing a specific target):
    /usr/bin/gmake --no-print-directory print-test search=sys*

  To build an executable, give full path to location:
    /usr/bin/gmake --no-print-directory ${PETSC_ARCH}/tests/sys/tests/ex1
  or make the test with NO_RM=1
```

编译测试并运行它：

```console
$ make test search=vec_is_sf_tests-ex1_basic_1
```

这可以构成你的基本工作流程。然而，在常规的编译和编辑中，通过搜索运行整个测试框架可能会很繁琐。因此先获取命令：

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

在构造搜索时，建议始终使用 `print-test` 而不是 `test`，以确保返回你需要的值。

三个基本且推荐的参数是：

- `search`（或 `s`）

  - 根据测试目标的名称进行搜索（见上文）

  - 使用熟悉的 glob 语法（类似 Unix 的 `ls` 命令）。示例：

    ```console
    $ make print-test search='vec_is*ex1*basic*1'
    ```

    Equivalently:

    ```console
    $ make print-test s='vec_is*ex1*basic*1'
    ```

  - 它也接受完整路径。示例：

    ```console
    $ make print-test s='src/vec/is/tests/ex1.c'
    ```

    ```console
    $ make print-test s='src/dm/impls/plex/tests/'
    ```

    ```console
    $ make print-test s='src/dm/impls/plex/tests/ex1.c'
    ```

- `query` 和 `queryval`（或 `q` 和 `qv`）

  - `query` 对应测试工具关键字，`queryval` 对应值。示例：

    ```console
    $ make print-test query='suffix' queryval='basic_1'
    ```

  - 调用 `config/query_tests.py` 查询测试（更多信息请参见 `config/query_tests.py --help`）。

  - 使用方法见下文，因为它有许多功能

- `searchin`（或 `i`）

  - 筛选上述搜索结果。示例：

    ```console
    $ make print-test s='src/dm/impls/plex/tests/ex1.c' i='*refine_overlap_2d*'
    ```

使用 GNU make 原生正则表达式功能进行搜索是为喜欢这种方式的人保留的，但大多数开发者可能更倾向上述方法：

- `gmakesearch`

  - 使用 GNU make 自带的筛选功能。

  - 速度快，但需要了解 GNU make 正则表达式语法，该语法使用 `%` 而不是 `*`

  - 限制也很大（例如不能使用两个 `%`）

  - 示例：

    ```console
    $ make test gmakesearch='vec_is%ex1_basic_1'
    ```

- `gmakesearchin`

  - 使用 GNU make 自带的筛选功能在上一次结果中搜索。示例：

    ```console
    $ make test gmakesearch='vec_is%1' gmakesearchin='basic'
    ```

### 基于查询的搜索

通过 `make test` 或 `make print-test` 进行的查询仅限于为当前活动的 `PETSC_ARCH` 生成的测试；需求不可用的测试不会出现。若要改为查询所有源定义，请使用

```console
$ ./config/query_tests.py --use-source --petsc-dir="$PETSC_DIR" requires '*GPU_AWARE*'
```

源查询可能返回当前配置无法构建或运行的测试。glob 会匹配满足模式的所有不同字段值，并返回这些字段值对应测试的并集。

注意，值字段中也接受 glob 风格匹配：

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

使用 `name` 字段等同于上述搜索：

- 示例：

  ```console
  $ make print-test query='name' queryval='vec_is*ex1*basic*1'
  ```

- 这可以与下文讨论的并集/交集查询结合使用

参数很难搜索。请考虑

```none
args: -ksp_monitor -pc_type ml -ksp_max_it 3
```

搜索词为

```none
ksp_monitor, pc_type ml, ksp_max_it
```

某些项会被忽略：

- 数字（参见上文的 `ksp_max_it`），但浮点数也会被忽略。
- 循环：`args: -pc_fieldsplit_diag_use_amat {{0 1}}` 会给出 `pc_fieldsplit_diag_use_amat` 作为搜索词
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

可以使用并集（`,`）和交集
（`|`）运算符在 `query` 字段中。也可以使用它们的替代拼写
（分别为 `%AND%` 和 `%OR%`）。当无法避免（可能多次）shell 展开，而该展开可能将 `|` 运算符解释为 shell 管道时，替代拼写很有用。示例：

- 所有使用 `cuda` 的示例以及所有使用 `hip` 的示例：

  ```console
  $ make print-test query='requires,requires' queryval='cuda,hip'
  # equivalently
  $ make print-test query='requires%AND%requires' queryval='cuda%AND%hip'
  ```

- 同时需要 triangle 和 ctetgen 的示例（测试的交集）

  ```console
  $ make print-test query='requires|requires' queryval='ctetgen,triangle'
  # equivalently
  $ make print-test query='requires%OR%requires' queryval='ctetgen%AND%triangle'
  ```

- 需要 `ctetgen` 或 `triangle` 的测试

  ```console
  $ make print-test query='requires,requires' queryval='ctetgen,triangle'
  # equivalently
  $ make print-test query='requires%AND%requires' queryval='ctetgen%AND%triangle'
  ```

- 查找 `cuda` 个示例（位于 `dm` 包中）。

  ```console
  $ make print-test query='requires|name' queryval='cuda,dm*'
  # equivalently
  $ make print-test query='requires%OR%name' queryval='cuda%AND%dm*'
  ```

下面是一种了解并集和交集运算符工作方式的方法：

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

仅运行 ctetgen 或 triangle 的测试总数为 500。它们共有 22 个共同测试，另有 478 个测试彼此独立运行。

并集和交集具有固定分组。因此这个字符串参数

```none
query='requires,requires|args' queryval='cuda,hip,*log*'
# equivalently
query='requires%AND%requires%OR%args' queryval='cuda%AND%hip%AND%*log*'
```

可以解读为

```none
requires:cuda && (requires:hip || args:*log*)
```

这很可能不是预期结果。

`query/queryval` 也支持否定（`!`，替代形式 `%NEG%`），但有限制。否定仅适用于其中包含相关字段的测试。因此，例如，对于以下参数

```console
query=requires queryval='!cuda'
# equivalently
query=requires queryval='%NEG%cuda'
```

仅当它们显式包含以下内容时才会匹配：

```
requires: !cuda
```

它不会匹配所有不需要 cuda 的情况。

### 调试 for 循环

较困难的问题之一是如何调试 for 循环，尤其是当部分参数会导致代码崩溃时。默认命名方案并不总能帮助弄清参数组合。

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

在这种情况下，技巧是使用 verbose 选项 `V=1`（对于 shell 脚本工作流则为 `-v`），让它显示命令：

```console
$ make test s='src/ksp/ksp/tests/ex9.c' i='*1' V=1
Using MAKEFLAGS: V=1 i=*1 s=src/ksp/ksp/tests/ex9.c
arch-osx-pkgs-opt-new/tests/ksp/ksp/tests/runex9_1.sh  -v
 ok ksp_ksp_tests-ex9_1+pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_diag_use_amat-0_pc_fieldsplit_type-additive # mpiexec  -n 1 ../ex9 -ksp_converged_reason -ksp_error_if_not_converged  -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_type additive > ex9_1.tmp 2> runex9_1.err
...
```

这仍然可能很难阅读并挑出所需内容。因此，可以利用你想要 `not ok` 这一事实，并结合 `#` 是分隔符这一点：

```console
$ make test s='src/ksp/ksp/tests/ex9.c' i='*1' v=1 | grep 'not ok' | cut -d# -f2
mpiexec  -n 1 ../ex9 -ksp_converged_reason -ksp_error_if_not_converged  -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_diag_use_amat 0 -pc_fieldsplit_type multiplicative > ex9_1.tmp 2> runex9_1.err
```

## PETSc 测试工具

PETSc 测试工具的目标有三方面。

1. 提供供其他测试工具使用的标准输出
2. 尽可能轻量，并轻松融入 PETSc 构建链
3. 提供所有测试的信息，即使某些测试因不满足配置要求而未构建或未运行。

在理解测试框架之前，应首先理解报告和日志记录的预期要求。

### 测试解析

添加或修改 `/*TEST ... TEST*/` 块后，使用以下命令测试其解析：

```console
$ ./config/testparse.py --test_file=path/to/example.c --verbosity=1
```

该命令会打印解析后的测试。检查此输出中是否存在缺失或不正确的字段。`config/gmakegentest.py` 在生成测试框架时使用此解析器。

## 测试输出标准：TAP

PETSc 测试系统设计为遵循 [Test Anything Protocol (TAP)](https://testanything.org/tap-specification.html)。

这是一个简单的标准，旨在让测试工具能够轻松协同工作。有一些库可以让输出更易于使用，其中包括 Git 团队使用的 sharness。不过，PETSc 测试和 TAP 规范本身很简单，因此我们使用自己的简单测试框架，该框架由每个文件都会 source 的单个 shell 脚本提供：`$PETSC_DIR/config/petsc_harness.sh`。

例如，考虑以下测试输入：

```yaml
test:
  suffix: 2
  output_file: output/ex138.out
  args: -f ${DATAFILESPATH}/matrices/small -mat_type {{aij baij sbaij}} -matload_block_size {{2 3}}
  requires: datafilespath
```

其示例输出如下：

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

符合 TAP 的大部分要求都体现在 shell 脚本中，因此我们重点描述这些脚本。

下面给出一个示例 shell 脚本。

```sh
#!/bin/sh
. petsc_harness.sh

petsc_testrun './ex1' ex1.tmp ex1.err ex1 ''
petsc_testrun 'diff ex1.tmp output/ex1.out' diff-ex1.tmp diff-ex1.err diff-ex1 ''

petsc_testend
```

`petsc_harness.sh` 是一个小型 shell 脚本，提供日志记录和报告功能 `petsc_testrun` 和 `petsc_testend`。

以下是测试框架输出的一小段示例。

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

对于开发者，可以通过修改 `$PETSC_DIR/config/example_template.py` 来修改写入文件的行。

要修改测试框架，可以修改 `$PETSC_DIR/config/petsc_harness.sh`。

### 补充提示

如果只想重新运行报告，请使用：

```console
$ config/report_tests.py
```

要查看完整选项，请使用：

```console
$ config/report_tests.py -h
```

要查看开销最大的五个测试的完整计时信息，请使用：

```console
$ config/report_tests.py -t 5
```
