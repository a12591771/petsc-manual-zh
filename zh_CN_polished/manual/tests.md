(sec_runningtests)=

# 运行 PETSc 测试

## 快速开始

运行测试前，用户应设置 `$PETSC_DIR` 和 `$PETSC_ARCH`；也可以像下面这样在命令行中指定这两个变量。

要检查库是否正常工作，请运行：

```console
$ make PETSC_DIR=<PETSC_DIR> PETSC_ARCH=<PETSC_ARCH> check
```

若要全面测试构建，从 `$PETSC_DIR` 目录运行：

```console
$ make PETSC_DIR=<PETSC_DIR> $PETSC_ARCH=<PETSC_ARCH> alltests
```

或

```console
$ make [-j <n>] test PETSC_ARCH=<PETSC_ARCH>
```

若要测试使用了 `--prefix` 选项配置的 PETSc，请从安装（前缀）目录运行：

```console
$ make [-j <n>] -f share/petsc/examples/gmakefile.test test
```

该命令会在当前目录中创建或使用 `tests/*` 目录来存放生成的测试文件。也可以通过额外参数 `TESTDIR=mytests` 将这些文件存放到其他位置。

要查看完整的选项列表，请运行：

```console
$ make help-test
```

## 理解测试输出及更多信息

运行完整测试套件（见上文）所需的时间取决于机器配置，可能从几分钟到几小时不等。请注意，目前我们没有机制可在批处理计算机系统上自动运行测试套件。要在这类系统上运行测试，必须通过批处理系统申请交互式计算节点，并在该节点上运行测试；这要求交互式计算节点上有可用的编译器。

测试报告系统根据 Test Anything Protocol (TAP) [^id2] 对测试进行分类。简而言之，类别如下：

- `ok` 测试通过。
- `not ok` 测试失败。
- `not ok #SKIP` 测试被跳过，通常是因为未满足构建要求（例如，测试需要外部求解器库，但 PETSc 配置时未启用该库）。
- `ok #TODO` 测试仍在开发中。

测试由一系列 shell 脚本组成。这些脚本根据测试源文件中的信息生成，并由 makefile 系统调用。测试在 `$PETSC_DIR/$PETSC_ARCH/tests` 目录下运行，其子目录结构与源代码树中的目录结构相同。测试安装时，默认目录为 `${PREFIX_DIR}/tests`，也可以通过 `TESTDIR` 更改位置。（参见 {any}`sec_directory`。）标签用于标明测试脚本在源代码树中的位置。例如，测试 `vec_vec_tutorials-ex6` 对应以下脚本，可以用下面的命令运行：

```console
$ make test search='vec_vec_tutorials-ex6'
```

（参见下文关于 `search` 的说明。）该测试标签对应的 shell 脚本是：

```console
$ $PETSC_DIR/$PETSC_ARCH/tests/vec/vec/tutorials/runex6.sh
```

这些 shell 脚本也可以在相应目录中独立运行，并且接受参数来显示运行的命令、更改参数等。使用脚本的 `-h` 选项可查看可用参数。

通常只需运行部分测试。我们的 makefile 使用 `gmake` 的通配符语法，其中 `%` 是通配符，通过 `search` 参数传入。搜索条件中不能使用两个通配符；如需实现相当于 `%pattern%` 的搜索，可使用 `searchin` 参数。示例通常带有默认参数，而我们经常需要用不同参数运行示例；此时可使用 `argsearch` 参数进行筛选。与 `searchin` 一样，`argsearch` 不使用通配符，而是检查指定字符串是否出现在参数中。

例如：

```console
$ make test search='ts*'                      # Run all TS examples
$ make test searchin='tutorials'              # Run all tutorials
$ make test search='ts*' searchin='tutorials' # Run all TS tutorials
$ make test argsearch='cuda'                  # Run examples with cuda in arguments
$ make test test-fail='1'
$ make test query='requires' queryval='*MPI_PROCESS_SHARED_MEMORY*'
```

调用测试前，先查看将要运行的目标会很有帮助。可以使用 `print-test` 目标：

```console
$ make print-test argsearch='cuda'
```

要查看所有将要运行的测试目标，可以使用以下命令：

```console
$ make print-test
```

有关测试系统的详细信息，请参阅 {doc}`PETSc 开发者文档 </developers/testing>`。

## 在自己的代码中使用测试框架

选择一个包名，例如 `mypkg`，并创建同名子目录，例如 `/path/to/mypackage/src/mypkg`。在该目录下名为 `tests` 或 `tutorials` 的任一子目录中，放置一个 PETSc makefile（例如 `src/ts/tutorials/makefile`），以及可由该 makefile 编译的独立测试应用程序。例如，可以运行：

```console
$ make mytest
```

在测试代码末尾添加格式化注释，说明应运行哪些测试，参见 {any}`test_harness`。还要选择一个用于编译和运行测试的目录，例如 `/path/to/mytests`。

使用以下命令构建并运行测试：

```console
$ make -f ${PETSC_DIR}/gmakefile.test TESTSRCDIR=/path/to/mypackage/src TESTDIR=/path/to/mytests pkgs=mypkg
```

目前还没有办法让测试代码同时链接到您自己的库。如有想法，欢迎联系我们讨论。

[^id2]: 参见 <https://testanything.org/tap-specification.html>
