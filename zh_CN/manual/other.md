# 其他PETSc特性

## 在进程子集上使用PETSc

希望仅在较大并行作业中的一部分MPI进程上使用PETSc，或希望使用“管理器”进程来协调“工作”PETSc进程的用户，应为 `PETSC_COMM_WORLD` 指定替代通信器，方法是直接设置其值，例如使用现有的MPI通信器 `comm`，

```
PETSC_COMM_WORLD = comm; /* To use a previously-defined MPI_Comm */
```

*在*调用 `PetscInitialize()` 之前，但显然要在调用之后
`MPI_Init()`.

(sec_options)=

## 运行时选项

允许用户在运行时轻松修改参数和选项对许多应用来说非常可取。PETSc提供了一种简单机制来实现这种定制。要打印给定程序的可用选项列表，只需在运行时指定选项 `-help`，例如，

```console
$ mpiexec -n 1 ./ex1 -help
```

注意所有运行时选项都对应于特定的PETSc例程，这些例程可以从程序内部显式调用以设置编译时默认值。对许多应用来说，结合编译时和运行时选择是很自然的。例如，在求解线性方程组时，可以通过调用以下内容来显式指定使用Krylov子空间求解器BiCGStab

```
KSPSetType(ksp, KSPBCGS);
```

然后可以在运行时用选项覆盖此选择

```
-ksp_type tfqmr
```

以选择无转置QMR算法。（有关详细信息，请参见 {any}`ch_ksp`。）

本节其余部分讨论运行时选项的细节。

(the_options_database_1)=

### 选项数据库

每个PETSc进程维护一个选项名称和值的数据库
（以文本字符串形式存储）。该数据库通过以下命令生成
`PetscInitialize()`，其C/C++和Fortran
变体分别如下：

```
PetscInitialize(int *argc, char ***args, const char *file, const char *help); // C
```

```fortran
call PetscInitialize(integer ierr) ! Fortran
```

参数 `argc` 和 `args`（仅在C/C++版本中）是通常命令行参数的地址，而 `file` 是可选文件的名称，该文件可以包含额外选项。默认情况下，该文件在用户主目录中称为 `.petscrc`。用户还可以通过环境变量 `PETSC_OPTIONS` 指定选项。选项按以下顺序处理：

1. 文件
2. 环境变量
3. 命令行

因此，命令行选项取代环境变量选项，而环境变量选项又取代选项文件。

指定选项的文件格式为

```none
-optionname possible_value
-anotheroptionname possible_value
...
```

所有选项名称必须以短横线（-）开头，且不能有中间空格。注意选项值也不能有中间空格，并且选项名称和值之间不能使用制表符。为了在PETSc中保持一致，我们采用以下格式
`-[prefix_]package_option`（例如，`-ksp_type`，
`-mat_view ::info`，或 `-mg_levels_ksp_type`）。

用户可以通过按以下格式向 `.petscrc` 文件添加别名，为任何选项名称指定别名（以避免输入有时很长的默认名称）

```none
alias -newname -oldname
```

例如，

```none
alias -kspt -ksp_type
alias -sd -start_in_debugger
```

在 `.petscrc` 文件中，可以通过在行的第一列使用 `#` 来放置注释。

### 选项前缀

选项前缀允许从选项数据库控制特定对象。例如，`PCMG` 为其嵌套的
`KSP` 对象；可以通过添加
`mg_coarse` 前缀来控制粗网格求解器，例如 `-mg_coarse_ksp_type preonly`。用户
也可以使用 `KSPSetOptionsPrefix()`、`DMSetOptionsPrefix()` ，
`SNESSetOptionsPrefix()`、`TSSetOptionsPrefix()` 以及类似
函数来分配自定义前缀，这对于具有多个或嵌套求解器的应用很有用。

### 从文件添加选项

PETSc可以使用 `PetscOptionsInsertFile()` 从文件加载额外选项，该函数也可以从命令行使用，例如 `-options_file my_options.opts`。

还可以将YAML文件与 `PetscOptionsInsertFileYAML()` 一起使用。例如，以下文件：

```{literalinclude} /../src/sys/tests/ex47-options.yaml
:language: yaml
```

对应于以下PETSc选项：

```{literalinclude} /../src/sys/tests/output/ex47_3_options.out
:end-before: '#End'
:language: none
:start-after: '#'
```

使用 `-options_file` 时，如果文件以标准YAML或JSON [^json] 扩展名结尾，或者使用 `:yaml` 后缀，例如 `-options_file my_options.yaml` 或 `-options_file my_options.txt:yaml`，PETSc将把该文件解析为YAML

PETSc还将检查选项文件本身的第一行，并在其匹配某些条件时将该文件解析为YAML，例如。

```{literalinclude} /../src/sys/tests/ex47-yaml_tag
:language: yaml
```

以及

```{literalinclude} /../src/sys/tests/ex47-yaml_doc
:language: yaml
```

都对应于选项

```{literalinclude} /../src/sys/tests/output/ex47_2_auto.out
:end-before: '#End'
:language: none
:start-after: '#'
```

### 用户定义的PetscOptions

PETSc程序中的任何子例程都可以使用以下命令向数据库添加条目

```
PetscOptionsSetValue(PetscOptions options, char *name, char *value);
```

尽管这很少这样做。要在数据库中定位选项，应使用以下命令

```
PetscOptionsHasName(PetscOptions options, char *pre, char *name, PetscBool *flg);
PetscOptionsGetInt(PetscOptions options, char *pre, char *name, PetscInt *value, PetscBool *flg);
PetscOptionsGetReal(PetscOptions options, char *pre, char *name, PetscReal *value, PetscBool *flg);
PetscOptionsGetString(PetscOptions options, char *pre, char *name, char *value, size_t maxlen, PetscBool  *flg);
PetscOptionsGetStringArray(PetscOptions options, char *pre, char *name, char **values, PetscInt *nmax, PetscBool *flg);
PetscOptionsGetIntArray(PetscOptions options, char *pre, char *name, PetscInt *value, PetscInt *nmax, PetscBool *flg);
PetscOptionsGetRealArray(PetscOptions options, char *pre, char *name, PetscReal *value, PetscInt *nmax, PetscBool *flg);
```

所有这些例程在找到对应选项时设置 `flg=PETSC_TRUE`，未找到时设置 `flg=PETSC_FALSE`。可选参数 `pre` 表示选项的真实名称是给定名称（去掉短横线“-”）前面加上前缀 `pre`。通常 `pre` 应设置为 `NULL`（Fortran中为 `PETSC_NULL_CHARACTER`）；其目的是允许某人在不知道各个选项名称的情况下重命名包中的所有选项。例如，使用块Jacobi预条件时，各个块上使用的 `KSP` 和 `PC` 方法可以通过选项控制
`-sub_ksp_type` 和 `-sub_pc_type`。

### 跟踪选项

跟踪用户指定的运行时选项的一种有用方法是使用 `-options_view`，它在 `stdout` 上于
`PetscFinalize()` 期间打印所有运行时选项的表格，这些选项是用户已
已指定。一个相关选项是`-options_left`，它会打印选项表，并指出在调用`PetscFinalize()`时任何*未*被请求的选项。此功能可用于检查某个选项是否已为特定PETSc对象（如求解器或矩阵格式）激活，或检查某个选项名是否可能被意外拼错。

选项`-options_monitor` `<viewer>`开启选项的默认监控。
`PetscOptionsMonitorSet()`可用于提供自定义监控器。
选项`-options_monitor_cancel`阻止由`PetscOptionsMonitorSet()`设置的监控器进行任何监控（但不阻止由`-options_monitor`设置的监控器）。

(sec_viewers)=

## 查看器：查看PETSc对象

PETSc采用一致的方案，通过以下形式的命令检查、打印和保存对象：

```
XXXView(XXX obj, PetscViewer viewer);
```

这里`obj`是类型为`XXX`的PETSc对象，其中`XXX`是
`Mat`、`Vec`、`SNES`等。有几种预定义的查看器。

- 为查看器传入零（`0`）会使对象被
  打印到屏幕；这在查看对象于一个时很有用。
  调试器中，但应避免在源代码中这样做。
- `PETSC_VIEWER_STDOUT_SELF`和`PETSC_VIEWER_STDOUT_WORLD`会导致
  对象被打印到屏幕。
- `PETSC_VIEWER_DRAW_SELF` `PETSC_VIEWER_DRAW_WORLD`会导致
  对象在默认X窗口中绘制。
- 传入由`PetscViewerDrawOpen()`获得的查看器会导致
  对象以图形方式显示。参见
  {any}`sec_graphics`了解更多关于PETSc图形支持的信息。
- 要将对象保存为ASCII格式的文件，用户创建
  查看器对象，使用命令
  `PetscViewerASCIIOpen(MPI_Comm comm, char* file, PetscViewer *viewer)`.
  此对象类似于`PETSC_VIEWER_STDOUT_SELF`（对于
  通信器为`MPI_COMM_SELF`）和`PETSC_VIEWER_STDOUT_WORLD`
  （对于并行通信器）。
- 要将对象保存为二进制格式的文件，用户创建
  查看器对象，使用命令
  `PetscViewerBinaryOpen(MPI_Comm comm, char* file, PetscViewerBinaryType type, PetscViewer *viewer)`.
  二进制I/O的细节将在下面讨论。
- 向量和矩阵对象可以传递给正在运行的MATLAB进程
  使用由以下命令创建的查看器：
  `PetscViewerSocketOpen(MPI_Comm comm, char *machine, int port, PetscViewer *viewer)`.
  参见{any}`sec_matlabsocket`。

用户可以通过调用以下命令，控制由`PetscViewerASCIIOpen()`创建的查看器打印ASCII对象的格式：

```
PetscViewerPushFormat(PetscViewer viewer, PetscViewerFormat format);
```

格式包括`PETSC_VIEWER_DEFAULT`、`PETSC_VIEWER_ASCII_MATLAB`和`PETSC_VIEWER_ASCII_IMPL`。特定于实现的格式，
`PETSC_VIEWER_ASCII_IMPL`，以最自然的方式显示对象
用于特定实现。

这些例程

```
PetscViewerPushFormat(PetscViewer viewer, PetscViewerFormat format);
PetscViewerPopFormat(PetscViewer viewer);
```

允许临时更改查看器的格式。

如上所述，可以通过首先使用`PetscViewerBinaryOpen()`打开二进制查看器，然后使用`MatView()`、`VecView()`等来以二进制格式输出PETSc对象。用于输入二进制对象的对应例程形式为`XXXLoad()`。特别是，矩阵和向量的二进制输入由以下例程处理：

```
MatLoad(Mat newmat, PetscViewer viewer);
VecLoad(Vec newvec, PetscViewer viewer);
```

如果查看器的通信器有多个进程，这些例程会生成并行矩阵和向量。具体的矩阵和向量格式由选项数据库确定；详情请参见手册页。

可以通过提供可选文件`matrixfilename.info`来为存储在磁盘上的矩阵提供有关矩阵数据的附加信息，其中`matrixfilename`是包含矩阵的文件的名称。可选文件的格式与`.petscrc`文件相同，并且（目前）可以包含以下内容：

```none
-matload_block_size <bs>
```

块大小指示如果矩阵被读入面向块的数据结构（例如`MATMPIBAIJ`）时要使用的块大小。对角线信息`s1,s2,s3,...`指示矩阵中哪些（块）对角线具有非零值。当`VecView()`或`MatView()`与二进制查看器一起使用时，信息文件会自动创建；因此，如果您使用`MatView()`保存具有给定块大小的矩阵，那么对该文件执行`MatLoad()`将自动使用保存的块大小。

(sec_viewfromoptions)=

### 从选项查看

命令行选项提供了一种特别方便的方式来查看PETSc对象。所有形式为`-xxx_view`的选项都接受以冒号（`:`）分隔的复合参数，这些参数指定查看器类型、格式和/或目标（例如文件名或套接字，如果适用）。例如，要快速导出一个包含矩阵的二进制文件，可以使用`-mat_view binary:matrix.out`，或者要输出到MATLAB兼容的ASCII文件，可以使用
`-mat_view ascii:matrix.m:ascii_matlab`。参见
`PetscOptionsCreateViewer()`手册页以了解完整细节，以及
`XXXViewFromOptions()`手册页（例如，
`PetscDrawSetFromOptions()`）以了解许多其他方便的命令行
选项。

### 使用查看器检查负载不平衡

`PetscViewer`格式`PETSC_VIEWER_LOAD_BALANCE`会使某些对象显示其不平衡的简单度量。例如

```none
-n 4 ./ex32 -ksp_view_mat ::load_balance
```

将显示

```none
Nonzeros: Min 162  avg 168  max 174
```

表明一个进程在矩阵中有162个非零项，每个进程的平均非零项数为168，最大非零项数为174。类似地，对于向量，可以通过例如以下方式查看负载平衡：

```none
-n 4 ./ex32 -ksp_view_rhs ::load_balance
```

负载平衡的测量也可以在程序内通过调用具有查看器格式的适当对象查看器来完成
`PETSC_VIEWER_LOAD_BALANCE`.

(sec_saws)=

## 将SAWs与PETSc一起使用

科学应用Web服务器SAWs [^saws]允许从浏览器或模型上下文协议（MCP）客户端监控正在运行的PETSc应用程序。要使用SAWs，您必须`configure` PETSc并使用选项`--download-saws`。使用SAWs的选项包括

- `-saws_options`      - 允许在 PETSc 选项数据库中设置值（仅在一个进程上有效）
- `-stack_view saws`   - 允许监视 PETSc 当前所在的栈帧；刷新以查看新位置
- `-ksp_monitor_saws`  - 监视 `KSP` 迭代
- `-snes_monitor_saws` - 监视 `SNES` 迭代
- `-xxx_view saws`     - 允许使用 SAWs 查看任何 PETSc 对象，例如 `-snes_view saws`
- `-ksp_saws_block`    - 在 `KSPSolve()` 结束时阻塞程序，以便可以继续使用 SAWs 查看 `KSP` 对象，而不是让程序结束
- `-snes_saws_block`   - 在 `SNESSolve()` 结束时阻塞程序，以便可以继续使用 SAWs 查看 `SNES` 对象，而不是让程序结束
- `-ts_saws_block`     - 在 `TSSolve()` 结束时阻塞程序，以便可以继续使用 SAWs 查看 `TS` 对象，而不是让程序结束

控制 SAWs 行为的选项包括

- `-saws_log filename`       - 将所有 SAWs 操作记录到文件中
- `-saws_https certfile`     - 使用带证书的 HTTPS 代替 HTTP
- `-saws_port_auto_select`   - 让 SAWs 选择端口号而不是使用 8080。端口号将打印到屏幕上的相应 URL 中
- `-saws_port port`          - 使用 `port` 代替 8080
- `-saws_root rootdirectory` - SAWs 浏览器将具有读取权限的本地目录
- `-saws_local`              - 使用本地文件系统获取 SAWs javascript 文件（它们必须位于 `rootdirectory/js` 中）

如果 PETSc 程序在启动时出错并显示错误消息 `Error in SAWs_Initialize() 11`，这可能表明端口已被占用。请使用以下选项重试：
`-saws_port_auto_select` 或 `-saws_port port` 选项。

要在浏览器中访问信息，请将其指向 `http://hostname:8080`，例如 `http://localhost:8080`。

要访问 MCP 服务器，请使用 URL `http://hostname:8080/mcp`。

可以通过运行 `src/snes/tutorials/ex19` 并搭配以下内容来完整测试 MCP 服务器能力：

```
./ex19 -snes_view saws -snes_saws_block
```

然后，从 [petsc_mcp_servers](https://gitlab.com/petsc/petsc_mcp_servers) 仓库的克隆运行

```
python petsc_mcp_client.py --url http://hostname:8080/mcp get
```

它将打印出有关 SAWs 的已发布信息。

另请参阅 `PetscSAWsBlock()` 的手册页，
`PetscObjectSAWsTakeAccess()`, `PetscObjectSAWsGrantAccess()`,
`PetscObjectSAWsSetBlock()`, `PetscStackSAWsGrantAccess()`
`PetscStackSAWsTakeAccess()`、`KSPMonitorSAWs()` 和
`SNESMonitorSAWs()`.

(sec_debugging)=

## 调试

PETSc 程序可以使用以下两种选项之一进行调试。

- `-start_in_debugger [(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` - 在调试器中启动所有进程
- `-on_error_attach_debugger [(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` - 仅在遇到错误时启动调试器

请注意，通常不能以在调试器中启动程序的常规方式调试 MPI 程序（因为那样无法建立 MPI 通信和远程进程）。

默认情况下，在 Linux 系统上使用 GNU 调试器 `gdb`，在 macOS 系统上使用 `lldb`

默认情况下，调试器将在新的 xterm（macOS 上为 Apple Terminal）中启动，以便在每个进程上运行单独的调试器，除非使用了 `noxterm` 选项。为了处理 MPI 启动阶段，应使用调试器命令 `cont` 继续在调试器中执行程序。通过调试器重新运行程序需要终止第一个作业并重新启动处理器；调试器中通常的 `run` 选项无法正确处理 MPI 启动，不应使用。并非所有调试器在所有机器上都能工作，用户可能需要尝试找到一个能正常工作的调试器。

您可以使用以下选项选择要调试的进程子集（其余进程仅在不带调试器的情况下运行）：

```none
-debugger_ranks rank1,rank2,...
```

其中您只需列出希望调试器运行的秩。

(sec_errors)=

## 错误处理

错误通过例程 `PetscError()` 处理。该例程检查错误处理程序栈并调用栈顶的处理程序。如果栈为空，则选择 `PetscTraceBackErrorHandler()`，它会尝试打印回溯。可以使用以下方式将新的错误处理程序放入栈中：

```
PetscPushErrorHandler(PetscErrorCode (*HandlerFunction)(int line, char *dir, char *file, char *message, int number, void*), void *HandlerContext)
```

`HandlerFunction()` 的参数是错误发生的行号、检测到错误的文件、相应目录、错误消息、错误整数以及
`HandlerContext.` 该例程

```
PetscPopErrorHandler()
```

移除最后一个错误处理程序并丢弃它。

PETSc 除了以下之外还提供两个额外的错误处理程序：
`PetscTraceBackErrorHandler()`:

```
PetscAbortErrorHandler()
PetscAttachDebuggerErrorHandler()
```

函数 `PetscAbortErrorHandler()` 在遇到错误时调用 abort，而 `PetscAttachDebuggerErrorHandler()` 在检测到错误时将调试器附加到正在运行的进程。在运行时，可以使用选项 `-on_error_abort` 或设置这些错误处理程序
`-on_error_attach_debugger [noxterm,][(gdb|lldb)]`
`[-display DISPLAY]`.

使用以下选项可以跟踪所有 PETSc 调用（有助于确定程序在未在调试器中运行时卡在哪里）：

```none
-log_trace [filename]
```

其中 `filename` 是可选的。默认情况下，跟踪信息打印到屏幕。这也可以通过以下命令设置：
`PetscLogTraceBegin(FILE*)`.

也可以通过使用以下命令捕获信号：

```
PetscPushSignalHandler(PetscErrorCode (*Handler)(int, PetscCtx), PetscCtx ctx);
```

默认处理程序 `PetscSignalHandlerDefault()` 调用
`PetscError()` 然后终止。通常，PETSc 中的信号
表示灾难性故障。用户提供的任何错误处理程序都应仅在退出前尝试清理。默认情况下，所有 PETSc 程序都会在 `PetscInitialize()` 中启用默认的 PETSc 信号处理程序，可以通过选项 `-no_signal_handler` 阻止这一点，该选项可以在命令行、~./petscrc 文件中提供，或通过调用

```
PetscCall(PetscOptionsSetValue(NULL, "-no_signal_handler", "true"));
```

每次调用 `PetscPushSignalHandler()` 都会保存它替换的信号处理程序，包括用户直接使用 `signal()` 或 `sigaction()`、加载器或其他库设置的处理程序。`PetscPopSignalHandler()` 恢复它们。

某些 Fortran 编译器/加载器默认会在发生段错误时打印 Fortran 调用栈的回溯。它们通过在程序启动时设置特殊的信号处理器来处理这一点。该特性便于无需启动调试器即可调试。如果已调用 `PetscPushSignalHandler()`，则不会发生此回溯，因此如果需要 Fortran 回溯，应将

```
PetscCallA(PetscOptionsSetValue(PETSC_NULL_OPTIONS,"-no_signal_handler","true",ierr))
```

**置于 ** 之前，即对 `PetscInitialize()` 的调用之前。这可以防止 PETSc 默认使用信号处理器。

有一个用于浮点异常的独立信号处理器。选项 `-fp_trap` 在运行时开启浮点陷阱，而例程

```
PetscFPTrapPush(PetscFPTrap flag);
```

可在程序内使用。`flag` 的值为 `PETSC_FP_TRAP_ON` 表示应捕获浮点异常，而值为
`PETSC_FP_TRAP_OFF`（默认值）表示它们应被
忽略。

```
PetscFPTrapPop(void);
```

应用于恢复调用 `PetscFPTrapPush()` 之前对浮点异常的先前处理方式。

使用一小组宏来使错误处理轻量化。这些宏在整个 PETSc 库中使用，应用程序员也可以使用它们。首次检测到错误时，应通过调用以下内容来设置它

```
SETERRQ(MPI_Comm comm, PetscErrorCode flag, char *message);
```

用户应使用以下内容检查所有 PETSc 例程（以及可能的用户定义例程）的返回码

```
PetscCall(PetscRoutine(...));
```

同样，所有内存分配都应使用以下内容检查

```
PetscCall(PetscMalloc1(n, &ptr));
```

如果在用户的所有库和代码中都遵循此过程，则任何错误默认都会生成错误位置的清晰回溯。

注意，宏 `PETSC_FUNCTION_NAME` 用于在错误回溯期间跟踪例程名称。用户无需在应用程序代码中担心此宏；但是，如果需要，用户可以通过在每个可能调用 `SETERRQ()`、`PetscCall()` 的用户定义例程之前设置此宏来利用此特性。下面给出了一个简单用法示例。

```
PetscErrorCode MyRoutine1()
{
    /* Declarations Here */
    PetscFunctionBeginUser;
    /* code here */
    PetscFunctionReturn(PETSC_SUCCESS);
}
```

(sec_complex)=

## 数值

PETSc 支持在 C、C++ 和 Fortran 编写的应用程序中使用复数。为此，我们采用 C99
`complex` 类型，或 PETSc 库的 C++ 版本，在其中
基本“标量”数据类型（在 PETSc 代码中由 `PetscScalar` 给出）被定义为 `complex`（对于使用模板化复数类库的机器为 `complex<double>`）。要处理复数，用户应使用附加选项运行 `configure`
`--with-scalar-type=complex`。该
{doc}`installation instructions </install/index>` 提供安装 PETSc 的详细说明。你可以使用
`--with-clanguage=c`（默认）来使用 C99 复数，或
`--with-clanguage=c++` 来使用 C++ 复数类型 [^cxx-note]。

回想一下，PETSc 库的每种配置都存储在由 `$PETSC_DIR/$PETSC_ARCH` 根据体系结构给出的不同目录中。因此，用于复数的库与用于实数的库分开维护。使用任何复数版本的 PETSc 时，*所有* 向量和矩阵元素都被视为复数，即使其虚部为零。当然，在使用 PETSc 库的复数版本时，可以选择仅使用复数的实部；但是，在代码中 *仅* 处理实数时，应使用用于实数的 PETSc 版本以获得最佳效率。

程序
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex11.c.html">KSP Tutorial ex11</a>
求解一个具有复数系数矩阵的线性方程组。其 Fortran 对应版本是
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex11f.F90.html">KSP Tutorial ex11f</a>.

## 并行通信

在消息传递环境中使用时，PETSc 内的所有通信都通过 MPI（消息传递接口标准 {cite}`mpi-final`）完成。任何包含 `petscsys.h`（或任何其他 PETSc 包含文件）的文件都可以自由使用任何 MPI 例程。

(sec_graphics)=

## 图形

PETSc 图形库无意与高质量图形包竞争。相反，它旨在便于与 PETSc 程序交互使用。我们敦促用户使用专业图形包生成出版质量的图形。如果用户希望将某些包接入 PETSc，他或她应发送消息至 [petsc-maint@mcs.anl.gov](mailto:petsc-maint@mcs.anl.gov)；我们将看看尝试提供直接接口是否合理。

### 将窗口用作 PetscViewers

为了绘制预定义的 PETSc 对象（如矩阵和向量），可以首先使用以下命令创建查看器

```
PetscViewerDrawOpen(MPI_Comm comm, char *display, char *title, int x, int y, int w, int h, PetscViewer *viewer);
```

该查看器可以传递给任何 `XXXView()` 例程。或者，可以使用命令行选项快速指定查看器格式，包括基于 `PetscDraw` 的格式；参见 {any}`sec_viewfromoptions`。

要直接绘制到查看器中，必须使用以下命令获得 `PetscDraw` 对象

```
PetscViewerDrawGetDraw(PetscViewer viewer, PetscDraw *draw);
```

然后可以调用任何 `PetscDrawXXX()` 命令来操作 `draw` 对象。如果以这种方式获得 `draw` 对象，则不要调用下面讨论的 `PetscDrawOpenX()` 命令。

预定义查看器 `PETSC_VIEWER_DRAW_WORLD` 和
`PETSC_VIEWER_DRAW_SELF`，可随时使用。它们的首次使用
将导致创建相应的窗口。

使用SDL3、TikZ和其他格式的实现可以通过`PetscDrawSetType()`选择，例如使用`-draw_type sdl3`。PETSc还可以生成电影；参见
`PetscDrawSetSaveMovie()`，并注意命令行选项也可以
很方便；参见`PetscDrawSetFromOptions()`手册页。

默认情况下，PETSc绘图工具使用私有颜色映射，这解决了由于外部程序破坏颜色映射而导致等高线图颜色选择不佳的问题。不幸的是，当鼠标在PETSc窗口和其他窗口之间移动时，这可能会导致颜色闪烁。或者，可以通过选项`-draw_x_shared_colormap`使用共享颜色映射。

### 简单Petsc绘图

使用默认格式，可以通过以下命令在X11窗口系统下直接打开一个不与查看器关联的窗口

```
PetscDrawCreate(MPI_Comm comm, char *display, char *title, int x, int y, int w, int h, PetscDraw *win);
PetscDrawSetFromOptions(win);
```

所有绘图例程都相对于窗口的坐标系和视口执行。默认情况下，绘图坐标从
`(0,0)`到`(1,1)`，其中`(0,0)`表示左下角
窗口的。应用程序可以使用以下命令更改窗口坐标

```
PetscDrawSetCoordinates(PetscDraw win, PetscReal xl, PetscReal yl, PetscReal xr, PetscReal yr);
```

默认情况下，图形将绘制在整个窗口中。要将绘图限制在窗口的一部分，可以使用以下命令

```
PetscDrawSetViewPort(PetscDraw win, PetscReal xl, PetscReal yl, PetscReal xr, PetscReal yr);
```

这些参数表示应在窗口中绘制的比例，必须满足
$0 \leq {\tt xl} \leq {\tt xr} \leq 1$和
$0 \leq {\tt yl} \leq {\tt yr} \leq 1.$

要绘制一条线，使用以下命令

```
PetscDrawLine(PetscDraw win, PetscReal xl, PetscReal yl, PetscReal xr, PetscReal yr, int cl);
```

参数`cl`表示线条的颜色（是0到255之间的整数）。预定义颜色列表可以在
`include/petscdraw.h`中找到，包括`PETSC_DRAW_BLACK`、
`PETSC_DRAW_RED`、`PETSC_DRAW_BLUE`等。

为确保所有图形实际上已经显示，应使用以下命令

```
PetscDrawFlush(PetscDraw win);
```

当使用双缓冲进行显示时（通过以下命令设置）

```
PetscDrawSetDoubleBuffer(PetscDraw win);
```

*所有*进程必须调用

```
PetscDrawFlush(PetscDraw win);
```

以交换缓冲区。从选项数据库中可以使用
`-draw_pause` `n`，这会导致PETSc应用程序暂停`n`
秒，每次`PetscDrawPause()`。时间为`-1`表示应用程序应暂停直到收到用户的鼠标输入。

可以使用以下命令绘制文本

```
PetscDrawString(PetscDraw win, PetscReal x, PetscReal y, int color, char *text);
PetscDrawStringVertical(PetscDraw win, PetscReal x, PetscReal y, int color, const char *text);
PetscDrawStringCentered(PetscDraw win, PetscReal x, PetscReal y, int color, const char *text);
PetscDrawStringBoxed(PetscDraw draw, PetscReal sxl, PetscReal syl, int sc, int bc, const char text[], PetscReal *w, PetscReal *h);
```

用户可以使用以下命令设置文本字体大小或确定它

```
PetscDrawStringSetSize(PetscDraw win, PetscReal width, PetscReal height);
PetscDrawStringGetSize(PetscDraw win, PetscReal *width, PetscReal *height);
```

### 线图

PETSc包含一组用于操作简单二维图的例程。这些以`PetscDrawAxisDraw()`开头的例程通常不由应用程序员直接使用。相反，程序员使用线图例程来绘制简单线图。如{ref}`listing below <listing_draw_test_ex3>`所示，线图通过以下命令创建

```
PetscDrawLGCreate(PetscDraw win, PetscInt ncurves, PetscDrawLG *ctx);
```

参数`ncurves`表示要绘制多少条曲线。可以使用以下命令向每条曲线添加点

```
PetscDrawLGAddPoint(PetscDrawLG ctx, PetscReal *x, PetscReal *y);
```

参数`x`和`y`是包含每条曲线下一个点值的数组。可以使用以下命令为每条曲线添加多个点

```
PetscDrawLGAddPoints(PetscDrawLG ctx, PetscInt n, PetscReal **x, PetscReal **y);
```

线图使用以下命令绘制（或重绘）

```
PetscDrawLGDraw(PetscDrawLG ctx);
```

不再需要的线图可以使用以下命令销毁

```
PetscDrawLGDestroy(PetscDrawLG *ctx);
```

要绘制新曲线，可以使用以下命令重置线图

```
PetscDrawLGReset(PetscDrawLG ctx);
```

线图自动确定两个轴上显示的值范围。用户可以使用以下命令更改这些默认值

```
PetscDrawLGSetLimits(PetscDrawLG ctx, PetscReal xmin, PetscReal xmax, PetscReal ymin, PetscReal ymax);
```

还可以更改轴的显示并为其添加标签。此过程首先通过以下命令获取轴上下文

```
PetscDrawLGGetAxis(PetscDrawLG ctx, PetscDrawAxis *axis);
```

可以分别使用以下命令设置轴的颜色和标签

```
PetscDrawAxisSetColors(PetscDrawAxis axis, int axis_lines, int ticks, int text);
PetscDrawAxisSetLabels(PetscDrawAxis axis, char *top, char *x, char *y);
```

可以使用选项`-nox`关闭所有图形。这将阻止打开任何窗口或执行任何绘图操作。这对于在图形开销过大时运行大型作业或计时很有用。

完整示例<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/classes/draw/tests/ex3.c.html">Draw Test ex3</a>如下。

(listing_draw_test_ex3)=

:::{admonition} 清单：`src/classes/draw/tests/ex3.c`
:name: snes-ex1

```{literalinclude} /../src/sys/classes/draw/tests/ex3.c
:end-before: /*TEST
```
:::

### 图形收敛监视器

对于线性和非线性求解器，默认例程允许以图形方式监视迭代方法的收敛性。这些可通过命令行使用`-ksp_monitor draw::draw_lg`和
`-snes_monitor draw::draw_lg`访问。另请参见
{any}`sec_kspmonitor`和{any}`sec_snesmonitor`。

### 在编译时禁用图形

要禁用所有基于 X 窗口的图形，请在运行 `configure` 时附加选项 `--with-x=0`。

(sec_developer_environments)=

# 开发环境

大多数编辑器或集成开发环境的编码风格通过[EditorConfig](https://editorconfig.org')在`.editorconfig`中定义。

## Emacs用户

许多PETSc开发者使用Emacs，它可以用作“简单”文本编辑器或综合开发环境。对于更集成的开发环境，我们建议使用[lsp-mode](https://emacs-lsp.github.io/lsp-mode/)（或[eglot](https://github.com/joaotavora/eglot)）配合[clangd](https://clangd.llvm.org/)。教clangd使用哪些编译标志最方便的方法是安装[Bear](https://github.com/rizsotto/Bear)（“build ear”）并运行：

```
bear make -B
```

这将完成PETSc的完全重建（`-B`），并将编译命令捕获到名为`compile_commands.json`的文件中，该文件将被clangd自动拾取。在构建示例或自己的项目时，可以使用相同的过程。它也可以用于任何其他支持clangd的编辑器，包括VS Code和Vim。当lsp-mode与[flycheck](https://www.flycheck.org/en/latest/)配合时，Emacs将提供实时反馈和语法检查，以及clangd提供的重构工具。

在较新的 Emacs 中安装软件包最简单的方法是使用“Options”菜单选择“Manage Emacs Packages”。

### 标签

有时跨项目交叉引用标签很有用。无论你是否使用 lsp-mode，使用 [GNU Global](https://www.gnu.org/software/global/)（安装 `gtags`）来提供反向查找（例如查找给定函数的所有调用点）都可能很有用，覆盖你可能处理/浏览的所有项目。PETSc 的标签可以通过运行 `make allgtags`（从 `$PETSC_DIR`）生成，或者可以通过运行如下命令为所有项目生成标签

```none
find $PETSC_DIR/{include,src,tutorials,$PETSC_ARCH/include} any/other/paths \
   -regex '.*\.\(cc\|hh\|cpp\|cxx\|C\|hpp\|c\|h\|cu\)$' \
   | grep -v ftn-auto | gtags -f -
```

从你的主目录或你存放源代码的任何位置。如果你正在进行大量更改，将其设置为 cron 作业或创建方便的别名以便轻松刷新会很有用。然后向 `~/.emacs` 添加以下内容以启用 gtags 并指定键绑定。

```emacs
(when (require 'gtags)
  (global-set-key (kbd "C-c f") 'gtags-find-file)
  (global-set-key (kbd "C-c .") 'gtags-find-tag)
  (global-set-key (kbd "C-c r") 'gtags-find-rtag)
  (global-set-key (kbd "C-c ,") 'gtags-pop-stack))
(add-hook 'c-mode-common-hook
          '(lambda () (gtags-mode t))) ; Or add to existing hook
```

GNU Global（`gtags`）方法的一个更基础的替代方案不需要添加软件包，是使用内置的 `etags` 功能。首先，从 PETSc 主目录运行 `make etags` 以生成文件 `$PETSC_DIR/TAGS`，然后在 Emacs 中运行

```none
M-x visit-tags-table
```

其中 `M` 表示 Emacs 的 Meta 键，并输入
`TAGS` 文件的名称。然后命令 `M-.` 将使 Emacs 找到
所需 PETSc 函数定义所在的文件和行号。任何 PETSc 文件中的任何字符串都可以用命令 `M-x tags-search` 找到。要查找重复出现的位置，只需使用 `M-,` 查找下一个出现位置。

## VS Code 用户

[VS Code](https://code.visualstudio.com/)（与下面描述的 {ref}`sec_visual_studio` 不同）是一个开源编辑器，具有丰富的扩展生态系统。它与 clangd 有 [出色的集成](https://marketplace.visualstudio.com/items?itemName=llvm-vs-code-extensions.vscode-clangd)，并会自动识别 `compile_commands.json`（由诸如 `bear make -B` 的命令生成）（见 {ref}`sec_developer_environments`）。如果你之前没有对特定代码编辑器的偏好，我们建议尝试 VS Code。

## Vi 和 Vim 用户

本节列出了对 PETSc 有用的 Vim 命令。用于配置 Vim 的命令可以放在 PETSc 目录顶部的 `.vimrc` 文件中，并会自动加载。

Vim 具有可配置的键映射：所有给出的以冒号开头的“命令模式”命令（例如 `:help`）都可以分配到“普通模式”中的短序列，大多数 Vim 用户就是这样使用他们最常用的命令的。

有关 {ref}`sec_developer_environments` 的讨论见上文，用于配置提供集成开发环境的 clangd。

### 标签

`tags` 功能可用于快速高效地搜索 PETSc 文件。要使用此功能，应首先检查文件 `$PETSC_DIR/CTAGS` 是否存在。如果此文件不存在，应通过从 PETSc 主目录运行 `make etags` 来生成它。一旦文件存在，用户应从 Vi/Vim 发出命令

```none
:set tags=CTAGS
```

从 `$PETSC_DIR` 目录，输入 `CTAGS` 文件的名称。命令 `:tag functionname` 将使 Vi/Vim 在当前窗口中打开所需 PETSc 函数定义所在的文件和行号。
`<Ctrl-o>` 将屏幕返回到你之前的位置。

命令 `:stag functionname` 将拆分当前窗口，然后在一半中打开该函数的文件和行号。有些人更喜欢这种方式，因为这样更容易将你正在编辑的文件与函数定义进行比较。

### Cscope 和 gtags

Vim 还可以使用 `cscope` 实用程序来导航源代码。它能做的一件基本 `tags` 功能无法做到的有用事情是搜索对符号的引用，而不是其定义，这对于重构很有用。命令

```none
:cs find s functionname
```

会打开 PETSc 中调用该函数的所有位置的列表，并打开你选择的文件和行。变体 `:scs find s functionname` 做同样的事情，但像 `stag` 一样拆分窗口。

PETSc 的 makefile 没有用于构建 cscope 数据库的命令，但 GNU Global 与 cscope 交叉兼容：调用 `make allgtags` 生成 gtags 数据库，并运行以下命令

```none
:set csprg=gtags-cscope
:cs add GTAGS
```

### 快速修复

与其退出编辑文件来构建库并检查错误或警告，调用 `:make` 会在不离开 Vim 的情况下运行 make 命令，并在“quickfix”窗口中收集错误和警告。将光标移到 quickfix 窗口中的某个错误或警告上并按 `<Enter>`，主窗口将跳转到出现错误的文件和行。以下命令会过滤掉 PETSc 的 make 输出中可能使 quickfix 窗口变得杂乱的行：

```none
:set efm^=%-GStarting\ make\ run\ on\ %.%#
:set efm^=%-GMachine\ characteristics:\ %.%#
:set efm^=%-G#define\ PETSC%.%#
```

### 自动补全和片段

在使用 PETSc 时，长函数名的自动补全可能会很有帮助。如果你有标签文件，可以在部分输入单词时按 `<Ctrl-N>`，调出潜在补全列表，然后可以用 `<Tab>` 从中选择。

更强大的自动补全（例如补全结构体的字段名）可通过可添加到 Vim 的外部插件获得，例如 [SuperTab](https://github.com/ervandew/supertab)、[VimCompletesMe](https://github.com/ackyshake/VimCompletesMe) 或 [YouCompleteMe](https://github.com/ycm-core/YouCompleteMe)。

同样地，可以添加插件来填充与PETSc编程相关的样板代码片段。一个这样的工具是[UltiSnips](https://github.com/sirver/UltiSnips)。

### Vim的LSP

有几个插件提供了相当于emacs的lsp-mode的功能：上面提到的YouCompleteMe是其中之一；另一个流行的是[ale](https://github.com/dense-analysis/ale)。这些插件可以检查语法错误、在后台检查编译错误，并提供用于重构的复杂工具。与lsp-mode一样，它们也依赖编译数据库，因此
`bear -- make -B`也应被用来生成该文件
`compile_commands.json`.

参见[在线教程](http://www.yolinux.com/TUTORIALS/LinuxTutorialAdvanced_vi.html)以获取更多Vi/Vim选项。

## Eclipse用户

如果您有兴趣在Eclipse中开发使用PETSc的代码，或在Eclipse中开发PETSc，并且了解如何在Eclipse中进行索引和构建库，请通过[petsc-dev@mcs.anl.gov](mailto:petsc-dev@mcs.anl.gov)联系我们。

在Eclipse中索引和构建PETSc的一种方法如下。

1. 打开
   “File$\rightarrow$Import$\rightarrow$Git$\rightarrow$Projects
   from Git”。在接下来的两个面板中，您可以添加现有的
   本地仓库，或通过提供URL从GitLab下载PETSc。大多数Eclipse发行版都自带Git支持。如果没有，
   请安装EGit插件。导入项目时，选择
   向导“Import as general project”。
   右键单击项目（或顶部的“File”菜单），然后选择
2. 右键单击项目（或顶部的“File”菜单）并选择
   选择“新建 $\rightarrow$ 转换为 C/C++ 项目（添加 C/C++
   项目类型指定为“Shared Library”。
   右键单击C项目并打开“Properties”面板。在
3. 右键单击 C 项目并打开“Properties”面板。在
   目录设置为$\rightarrow$，并确保“Generate Makefiles
   将目录设置为 `$PETSC_DIR`，并确保“Generate Makefiles
   自动生成”未被选中。在“C/C++ 小节下
   General$\rightarrow$路径和符号”，添加 PETSc 路径
   在Eclipse外部正常配置PETSc以生成makefile，然后

> ```none
>      $PETSC_DIR/include
>      $PETSC_DIR/$PETSC_ARCH/include
>
> Under the section “C/C++ General\ :math:`\rightarrow`\ index”, choose
> “Use active build configuration”.
> ```

1. 在Eclipse中构建项目。源代码将由
   Eclipse解析。
   Eclipse。

如果从 Mac OS X 的 Dock 启动 Eclipse，`.bashrc` 将不会被加载（出于安全原因，这是 OS X 的已知行为）。如果你设置环境变量 `$PETSC_DIR` 和
`$PETSC_ARCH` 位于 `.bashrc` 中。一种涉及替换可执行文件的解决方案
可在以下位置找到：
`` `/questions/829749/launch-mac-eclipse-with-environment-variables-set `` \</questions/829749/launch-mac-eclipse-with-environment-variables-set>\`\_\_。
或者，你可以手动添加 `$PETSC_DIR` 和 `$PETSC_ARCH`，位于“Properties $\rightarrow$ C/C++ Build $\rightarrow$ Environment”下。

右键单击您的C项目并选择“Properties

1. 右键单击你的 C 项目并选择“Properties
   $\rightarrow$ C/C++ Build $\rightarrow$ 设置”
2. 选项。选择“Includes”并添加所需的PETSc路径，
   在Linker标题下选择“Libraries”并设置库搜索

```none
$PETSC_DIR/include
$PETSC_DIR/$PETSC_ARCH/include
```

1. 路径：
   另一位PETSc用户提供了以下步骤来为PETSc构建Eclipse索引，该索引可用于他们自己的代码，而无需将PETSc源代码编译到他们的项目中。

```none
   $PETSC_DIR/$PETSC_ARCH/lib

and the libraries, for example
```

```none
m, petsc, stdc++, mpichxx, mpich, lapack, blas, gfortran, dl, rt,gcc_s, pthread, X11
```

在用户项目源代码目录中，创建一个指向PETSc

1. 在用户项目源代码目录中，创建一个指向 PETSc 的符号链接
   `src/` 目录。
2. 在项目资源管理器中右键单击项目，然后选择“Index
   随后按说明操作。
3. 在项目资源管理器中右键单击PETSc符号链接，然后选择
   $\rightarrow$ Rebuild”。现在应已构建索引。
4. PETSc与项目一起。
   有关将Eclipse与基于PETSc的应用程序一起使用的更多示例，请参阅LaMEM的文档[^lamem]。
   Qt Creator用户

有关将 Eclipse 与基于 PETSc 的应用程序结合使用的更多示例，请参阅 LaMEM 的文档 [^lamem]。

## 创建项目

此信息由 Mohammad Mirzadeh 提供。Qt Creator IDE 是 Qt SDK 的一部分，Qt SDK 是为使用 C++ 进行跨平台 GUI 编程而开发的。它可在 GPL v3、LGPL v2 和商业许可下获得，并可作为 Qt SDK 的一部分或作为独立软件获取。它支持使用跨平台 `qmake` 和 CMake 构建系统自动生成 makefile，也允许导入基于现有（可能是手写的）makefile 的项目。Qt Creator 具有可视化调试器，使用 GDB 和 LLDB（在 Linux 和 OS X 上）或 Microsoft’s CDB（在 Microsoft Windows 上）作为后端。它还具有 Valgrind 的“memcheck”和“callgrind”工具的接口，用于检测内存泄漏和分析代码。它内置支持多种版本控制系统，包括 git、mercurial 和 subversion。最后，Qt Creator 配备了自动补全、函数查找和代码重构工具。这使人们能够轻松浏览源文件、查找相关函数并在整个项目中重构它们。

### 创建项目

使用 Qt Creator 与 `qmake` 时，需要一个 `.pro` 文件。此配置文件告知 Qt Creator 所有构建/编译选项以及源文件位置。可以从一个空白的 `.pro` 文件开始，并根据需要填写配置选项。例如：

```none
# The name of the application executable
TARGET = ex1

# There are two ways to add PETSc functionality
# 1-Manual: Set all include path and libs required by PETSc
PETSC_INCLUDE = path/to/petsc_includes # e.g. obtained via running `make getincludedirs'
PETSC_LIBS = path/to/petsc_libs # e.g. obtained via running `make getlinklibs'

INCLUDEPATH += $$PETSC_INCLUDES
LIBS += $$PETSC_LIBS

# 2-Automatic: Use the PKGCONFIG functionality
# NOTE: petsc.pc must be in the pkgconfig path. You might need to adjust PKG_CONFIG_PATH
CONFIG += link_pkgconfig
PKGCONFIG += PETSc

# Set appropriate compiler and its flags
QMAKE_CC = path/to/mpicc
QMAKE_CXX = path/to/mpicxx # if this is a cpp project
QMAKE_LINK = path/to/mpicxx # if this is a cpp project

QMAKE_CFLAGS   += -O3 # add extra flags here
QMAKE_CXXFLAGS += -O3
QMAKE_LFLAGS   += -O3

# Add all files that must be compiled
SOURCES += ex1.c source1.c source2.cpp

HEADERS += source1.h source2.h

# OTHER_FILES are ignored during compilation but will be shown in file panel in Qt Creator
OTHER_FILES += \
    path/to/resource_file \
    path/to/another_file
```

在此示例中，关键字包括：

- `TARGET`：应用程序可执行文件的名称。
- `INCLUDEPATH`：在编译时用于指向所需的包含
  文件。本质上，它被用作 `-I \$\$INCLUDEPATH` 标志，用于
  编译器。这应包含所有应用程序特定的头
  文件以及与 PETSc 相关的文件（可通过
  `make getincludedirs`).
- `LIBS`：定义所有必需的外部库，以与
  应用程序链接。要获取 PETSc 的链接库，请使用
  `make getlinklibs`.
- `CONFIG`：供 `qmake` 使用的配置选项。此处，
  选项 `link_pkgconfig` 指示 `qmake` 在内部使用
  `pkgconfig` 来解析 `INCLUDEPATH` 和 `LIBS` 变量。
- `PKGCONFIG`：配置文件的名称（即 `.pc` 文件——
  此处为 `petsc.pc`）以传递给 `pkgconfig`。请注意，要让此
  功能正常工作，`petsc.pc` 必须位于路径中，这可能
  需要调整 `PKG_CONFIG_PATH` 环境变量。有关
  更多信息，请参见
  [Qt Creator 文档](https://doc.qt.io/qtcreator/creator-build-settings.html)。
- `QMAKE_CC` 和 `QMAKE_CXX`：定义使用哪些 C/C++ 编译器。
- `QMAKE_LINK`：定义要使用的适当链接器。相关，如果
  编译 C++ 项目。
- `QMAKE_CFLAGS`、`QMAKE_CXXFLAGS` 和 `QMAKE_LFLAGS`：设置
  相应的编译和链接标志。
- `SOURCES`：要编译的源文件。
- `HEADERS`：应用程序所需的头文件。
- `OTHER_FILES`：要包含的其他文件（源文件、头文件或任何其他
  扩展名）。请注意，此处放置的源文件均不会
  被编译。

可以在 `.pro` 文件中包含更多选项；请参见
<https://doc.qt.io/qt-5/qmake-project-files.html>. Once the `.pro` file
生成后，用户可以通过 Qt Creator 直接打开它。打开后，可选择创建两种不同的构建选项，调试和发布，并在两者之间切换。有关使用 Qt Creator 界面及 IDE 其他更高级方面的更多信息，请参阅 <https://www.qt.io/qt-features-libraries-apis-tools-and-ide/>

(sec_visual_studio)=

## Visual Studio 用户

要在 Microsoft Visual Studio 中使用 PETSc，必须使用其对应的 makefile 编译一个 PETSc 示例，然后将此构建中使用的所有编译器和链接器选项转录到 Visual Studio 项目文件中，采用 Visual Studio 项目设置中的适当格式。

## Xcode IDE 用户

关于在 macOS 上使用标准 Unix 命令行工具进行开发的方法，请参见 {any}`doc_macos_install`。以下信息仅适用于你计划在 Xcode IDE 中编写代码的情况。

### 用于 macOS 应用程序的 Apple Xcode IDE

按照 `$PETSC_DIR/systems/Apple/OSX/bin/makeall` 中的说明，构建适合在 Xcode 中使用的 PETSc 框架和文档。

然后，你可以使用 PETSc 框架在
`$PETSC_DIR/arch-osx/PETSc.framework` 中，以 Apple 的常规方式
框架。请参见以下位置的示例
`$PETSC_DIR/systems/Apple/OSX/examples`。在 Xcode 中工作时，一些
例如函数名补全等功能应对所有 PETSc 函数以及 MPI 函数有效。你还必须链接 Apple
`Accelerate.framework`.

### 用于 iPhone/iPad iOS 应用程序的 Apple Xcode IDE

按照
`$PETSC_DIR/systems/Apple/iOS/bin/iosbuilder.py` 中的说明构建 PETSc
库，以便在 iPhone/iPad 上使用。

然后，你可以使用 PETSc 静态库在
`$PETSC_DIR/arch-osx/libPETSc.a` 中，以 Apple 的常规方式
库，在你的 iOS XCode 项目中；请参见以下位置的示例
`$PETSC_DIR/systems/Apple/iOS/examples`。你还必须链接
Apple `Accelerate.framework`。

该过程的详细讨论见 [高性能代码迁移到 Android 和 iOS 的技术比较](https://www.researchgate.net/publication/308973080_Comparison_of_Migration_Techniques_for_High-Performance_Code_to_Android_and_iOS)。

对于 Android，必须将独立的 bin 文件夹放在路径中，以便编译器可见。

自 2017 年以来，安装过程尚未在 iOS 或 Android 上测试。

```{rubric} 脚注
```

[^saws]: [SAWs on GitLab](https://gitlab.com/petsc/saws)

[^cxx-note]: 请注意，将 PETSc 与 C++ 一起使用并不需要此选项

[^lamem]: 请参见 `doc/` 目录，位于 <https://bitbucket.org/bkaus/lamem>

[^json]: JSON 是 YAML 的子集
