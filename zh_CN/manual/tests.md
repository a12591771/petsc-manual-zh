(sec_runningtests)=

# 运行 PETSc 测试

## 测试快速入门

用户应设置
在运行测试前设置 `$PETSC_DIR` 和 `$PETSC_ARCH`，或者可以
在命令行中如下提供它们。

要检查库是否正常工作，请执行：

```console
$ make PETSC_DIR=<PETSC_DIR> PETSC_ARCH=<PETSC_ARCH> check
```

对于构建的全面测试，从 `$PETSC_DIR` 的通用调用是：

```console
$ make PETSC_DIR=<PETSC_DIR> $PETSC_ARCH=<PETSC_ARCH> alltests
```

或

```console
$ make [-j <n>] test PETSC_ARCH=<PETSC_ARCH>
```

对于 `configure` 的测试（使用了 `--prefix` 选项），从安装（前缀）目录进行的一般调用方式为：

```console
$ make [-j <n>] -f share/petsc/examples/gmakefile.test test
```

这将在当前目录中创建/使用目录 `tests/*` 来存放生成的测试文件。您可以传递额外参数 `TESTDIR=mytests` 将这些生成的文件放到其他地方。

要获取完整选项列表，请使用

```console
$ make help-test
```

## 理解测试输出及更多信息

根据您机器的配置，运行完整测试套件
（上面）可能需要几分钟到几小时。请注意
目前我们没有在批处理计算机系统上自动运行测试套件的机制，除了通过批处理系统获得交互式计算节点并在该节点上运行测试（这假设交互式计算节点上可用编译器。

测试报告系统根据测试任意协议 (TAP) [^id2] 对它们进行分类。简而言之，类别有

- `ok` 测试通过。
- `not ok` 测试失败。
- `not ok #SKIP` 测试被跳过，通常是因为构建
  要求未满足（例如，外部求解器库
  是必需的，但 PETSc 未针对该库进行 `configure`。）
  编译链接它）。
- `ok #TODO` 测试正在由开发者开发中。

测试是一系列 shell 脚本，由测试源文件中包含的信息生成，由 makefile 系统调用。测试在 `$PETSC_DIR/$PETSC_ARCH/tests` 中运行，其下方目录与源代码树相同。对于测试安装，默认位置是 `${PREFIX_DIR}/tests`，但可以通过 `TESTDIR` 位置更改。（参见 {any}`sec_directory`）。标签用于表示它在源代码树中的位置。例如，测试 `vec_vec_tutorials-ex6`，可以例如通过以下命令运行

```console
$ make test search='vec_vec_tutorials-ex6'
```

（参见下面关于 `search` 的讨论），表示 shell 脚本：

```console
$ $PETSC_DIR/$PETSC_ARCH/tests/vec/vec/tutorials/runex6.sh
```

这些 shell 脚本可以在那些目录中独立运行，并接受参数以显示运行的命令、更改参数等。使用
shell 脚本的 `-h` 选项来查看这些选项。

通常，您只想运行一部分测试。我们的 makefile 使用
`gmake` 的通配符语法。在此语法中，`%` 是通配符
字符，并通过 `search` 参数传入。搜索中不能使用两个通配符，因此使用 `searchin` 参数来提供等效于 `%pattern%` 搜索的功能。默认示例具有默认参数，我们经常希望用各种参数测试示例；我们使用 `argsearch` 参数进行这些搜索。与 `searchin` 类似，它不使用通配符，而是检查字符串是否在参数中。

一些示例是：

```console
$ make test search='ts*'                      # Run all TS examples
$ make test searchin='tutorials'              # Run all tutorials
$ make test search='ts*' searchin='tutorials' # Run all TS tutorials
$ make test argsearch='cuda'                  # Run examples with cuda in arguments
$ make test test-fail='1'
$ make test query='requires' queryval='*MPI_PROCESS_SHARED_MEMORY*'
```

在调用测试之前，查看将运行哪些目标很有用。`print-test` 目标有助于此：

```console
$ make print-test argsearch='cuda'
```

要查看将运行的所有测试目标，可以使用此命令：

```console
$ make print-test
```

要了解有关测试系统细节的更多信息，可以查看 {doc}`the PETSc developers documentation </developers/testing>`。

## 为您自己的代码使用测试框架

选择一个包名，例如 `mypkg`，并创建一个具有该名称的子目录，比如 `/path/to/mypackage/src/mypkg`。在该目录的任何名为 `tests` 或 `tutorials` 的子目录中放置一个 PETSc makefile，例如，
`src/ts/tutorials/makefile` 以及 makefile 可以编译的独立测试应用程序，例如

```console
$ make mytest
```

在测试代码底部包含一个格式化注释，指示应运行哪些测试，参见 {any}`test_harness`。还要选择一个希望编译和运行测试的目录，比如 `/path/to/mytests`。

您可以使用以下命令构建和运行测试

```console
$ make -f ${PETSC_DIR}/gmakefile.test TESTSRCDIR=/path/to/mypackage/src TESTDIR=/path/to/mytests pkgs=mypkg
```

目前还没有机制让您的测试代码也链接到您的库，请联系我们获取想法。

[^id2]: 请参见 <https://testanything.org/tap-specification.html>
