# PETSc 的其他特性

## 在部分进程上使用 PETSc

如果要在较大的并行作业中仅让部分 MPI 进程使用 PETSc，或使用“管理器”进程协调运行 PETSc 的“工作进程”，应直接设置 `PETSC_COMM_WORLD` 的值，将其指定为其他通信器。例如，要使用已有的 MPI 通信器 `comm`，可写为：

```
PETSC_COMM_WORLD = comm; /* To use a previously-defined MPI_Comm */
```

必须在调用 `PetscInitialize()` *之前*设置，但显然要在调用 `MPI_Init()` 之后设置。

(sec_options)=

## 运行时选项

许多应用都需要用户能够在运行时方便地修改参数和选项。PETSc 提供了一种简单的定制机制。要查看某个程序可用的选项列表，只需在运行时指定 `-help` 选项，例如：

```console
$ mpiexec -n 1 ./ex1 -help
```

注意，每个运行时选项都对应一个特定的 PETSc 例程；在程序中显式调用该例程，可以设置编译时默认值。许多应用会结合使用编译时和运行时设置。例如，求解线性方程组时，可以调用以下例程，指定使用 Krylov 子空间求解器 BiCGStab：

```
KSPSetType(ksp, KSPBCGS);
```

之后，可在运行时通过以下选项覆盖这一设置：

```
-ksp_type tfqmr
```

选择无转置 QMR 算法。（详情请参见 {any}`ch_ksp`。）

本节其余部分将详细介绍运行时选项。

(the_options_database_1)=

### 选项数据库

每个 PETSc 进程都维护一个选项数据库，其中保存选项名称及其值（均以文本字符串形式存储）。调用 `PetscInitialize()` 时会生成该数据库。该函数的 C/C++ 和 Fortran 版本分别如下：

```
PetscInitialize(int *argc, char ***args, const char *file, const char *help); // C
```

```fortran
call PetscInitialize(integer ierr) ! Fortran
```

参数 `argc` 和 `args`（仅适用于 C/C++ 版本）分别是通常命令行参数的地址；`file` 是可选文件的名称，该文件可包含其他选项。默认情况下，此文件位于用户主目录下，名为 `.petscrc`。用户还可以通过环境变量 `PETSC_OPTIONS` 指定选项。选项按以下顺序处理：

1. 文件
2. 环境变量
3. 命令行

因此，命令行选项会覆盖环境变量中的选项，而环境变量中的选项又会覆盖选项文件中的选项。

指定选项的文件格式为

```none
-optionname possible_value
-anotheroptionname possible_value
...
```

所有选项名称都必须以连字符（-）开头，且名称中不能包含空格。选项值中也不能包含空格，选项名称和值之间不能使用制表符。为保持 PETSc 中选项格式的一致性，选项采用以下形式：
`-[prefix_]package_option`（例如，`-ksp_type`、
`-mat_view ::info` 或 `-mg_levels_ksp_type`）。

用户可以在 `.petscrc` 文件中按以下格式为选项指定别名，避免输入有时较长的默认名称：

```none
alias -newname -oldname
```

例如，

```none
alias -kspt -ksp_type
alias -sd -start_in_debugger
```

在 `.petscrc` 文件中，可以在行首使用 `#` 添加注释。

### 选项前缀

选项前缀允许通过选项数据库控制特定对象。例如，`PCMG` 会为其嵌套的 `KSP` 对象添加前缀；添加 `mg_coarse` 前缀即可控制粗网格求解器，例如使用 `-mg_coarse_ksp_type preonly`。也可以使用 `KSPSetOptionsPrefix()`、`DMSetOptionsPrefix()`、`SNESSetOptionsPrefix()`、`TSSetOptionsPrefix()` 等函数设置自定义前缀，这对于包含多个求解器或嵌套求解器的应用很有用。

### 从文件添加选项

PETSc 可以使用 `PetscOptionsInsertFile()` 从文件加载其他选项，也可以通过命令行调用，例如 `-options_file my_options.opts`。

还可以使用 `PetscOptionsInsertFileYAML()` 加载 YAML 文件。例如，以下文件：

```{literalinclude} /../src/sys/tests/ex47-options.yaml
:language: yaml
```

对应的 PETSc 选项如下：

```{literalinclude} /../src/sys/tests/output/ex47_3_options.out
:end-before: '#End'
:language: none
:start-after: '#'
```

使用 `-options_file` 时，如果文件名以标准 YAML 或 JSON [^json] 扩展名结尾，或者带有 `:yaml` 后缀，PETSc 就会将文件解析为 YAML。例如：`-options_file my_options.yaml` 或 `-options_file my_options.txt:yaml`。

PETSc 还会检查选项文件的第一行；如果该行符合特定条件，也会将文件解析为 YAML。例如：

```{literalinclude} /../src/sys/tests/ex47-yaml_tag
:language: yaml
```

此外，

```{literalinclude} /../src/sys/tests/ex47-yaml_doc
:language: yaml
```

这两个文件都对应于以下选项：

```{literalinclude} /../src/sys/tests/output/ex47_2_auto.out
:end-before: '#End'
:language: none
:start-after: '#'
```

### 用户定义的 `PetscOptions`

PETSc 程序中的任何子程序都可以使用以下命令向数据库添加条目：

```
PetscOptionsSetValue(PetscOptions options, char *name, char *value);
```

不过，这种做法并不常见。要查询数据库中的选项，应使用以下命令：

```
PetscOptionsHasName(PetscOptions options, char *pre, char *name, PetscBool *flg);
PetscOptionsGetInt(PetscOptions options, char *pre, char *name, PetscInt *value, PetscBool *flg);
PetscOptionsGetReal(PetscOptions options, char *pre, char *name, PetscReal *value, PetscBool *flg);
PetscOptionsGetString(PetscOptions options, char *pre, char *name, char *value, size_t maxlen, PetscBool  *flg);
PetscOptionsGetStringArray(PetscOptions options, char *pre, char *name, char **values, PetscInt *nmax, PetscBool *flg);
PetscOptionsGetIntArray(PetscOptions options, char *pre, char *name, PetscInt *value, PetscInt *nmax, PetscBool *flg);
PetscOptionsGetRealArray(PetscOptions options, char *pre, char *name, PetscReal *value, PetscInt *nmax, PetscBool *flg);
```

找到对应选项时，所有这些例程都会将 `flg` 设为 `PETSC_TRUE`；未找到时则设为 `PETSC_FALSE`。可选参数 `pre` 指定选项前缀：选项的实际名称由前缀 `pre` 与给定名称（去掉前导短横线“-”）拼接而成。通常应将 `pre` 设为 `NULL`（Fortran 中为 `PETSC_NULL_CHARACTER`）。使用此前缀，可以在不了解包中各个选项名称的情况下，统一重命名这些选项。例如，使用块 Jacobi 预条件时，可以通过选项 `-sub_ksp_type` 和 `-sub_pc_type` 控制各个块所用的 `KSP` 和 `PC` 方法。

### 跟踪选项

跟踪用户指定的运行时选项，一种实用的方法是使用 `-options_view`。该选项会在调用 `PetscFinalize()` 时将用户指定的所有运行时选项打印到 `stdout`。相关选项 `-options_left` 会打印选项表，并指出调用 `PetscFinalize()` 时尚未被查询的选项。借助此功能，可以检查某个选项是否已对特定 PETSc 对象（例如求解器或矩阵格式）生效，也可以排查选项名称是否拼写错误。

选项 `-options_monitor` `<viewer>` 可启用默认的选项监控。调用 `PetscOptionsMonitorSet()` 可以设置自定义监控器。
选项 `-options_monitor_cancel` 会取消由 `PetscOptionsMonitorSet()` 设置的监控器所执行的监控，但不会取消由 `-options_monitor` 启用的监控。

(sec_viewers)=

## 查看器：查看 PETSc 对象

PETSc 使用统一的接口来查看、打印和保存对象，形式如下：

```
XXXView(XXX obj, PetscViewer viewer);
```

这里，`obj` 是类型为 `XXX` 的 PETSc 对象，`XXX` 可以是 `Mat`、`Vec`、`SNES` 等类型。PETSc 提供了多种预定义的查看器。

- 将零（`0`）作为查看器传入，会把对象打印到屏幕上。这在调试器中查看对象时很有用，但应避免在源代码中使用。
- `PETSC_VIEWER_STDOUT_SELF` 和 `PETSC_VIEWER_STDOUT_WORLD` 会将对象打印到屏幕上。
- `PETSC_VIEWER_DRAW_SELF` 和 `PETSC_VIEWER_DRAW_WORLD` 会在默认的 X 窗口中绘制对象。
- 传入由 `PetscViewerDrawOpen()` 获得的查看器，会以图形方式显示对象。有关 PETSc 图形支持的更多信息，请参见 {any}`sec_graphics`。
- 要将对象保存为 ASCII 格式的文件，可以使用以下命令创建查看器对象：
  `PetscViewerASCIIOpen(MPI_Comm comm, char* file, PetscViewer *viewer)`。
  该查看器类似于 `PETSC_VIEWER_STDOUT_SELF`（通信器为 `MPI_COMM_SELF` 时）和 `PETSC_VIEWER_STDOUT_WORLD`（使用并行通信器时）。
- 要将对象保存为二进制格式的文件，可以使用以下命令创建查看器对象：
  `PetscViewerBinaryOpen(MPI_Comm comm, char* file, PetscViewerBinaryType type, PetscViewer *viewer)`。
  关于二进制 I/O 的详细信息见下文。
- 向量和矩阵对象可以通过查看器发送给正在运行的 MATLAB 进程。查看器可通过以下命令创建：
  `PetscViewerSocketOpen(MPI_Comm comm, char *machine, int port, PetscViewer *viewer)`。
  参见 {any}`sec_matlabsocket`。

用户可以调用以下函数，控制由 `PetscViewerASCIIOpen()` 创建的查看器以 ASCII 格式输出对象时所采用的格式：

```
PetscViewerPushFormat(PetscViewer viewer, PetscViewerFormat format);
```

可选格式包括 `PETSC_VIEWER_DEFAULT`、`PETSC_VIEWER_ASCII_MATLAB` 和 `PETSC_VIEWER_ASCII_IMPL`。其中，`PETSC_VIEWER_ASCII_IMPL` 是特定实现的格式，会以该实现最自然的方式显示对象。

以下例程

```
PetscViewerPushFormat(PetscViewer viewer, PetscViewerFormat format);
PetscViewerPopFormat(PetscViewer viewer);
```

可用以下例程临时更改查看器的格式。

如上所述，要以二进制格式输出 PETSc 对象，可以先用 `PetscViewerBinaryOpen()` 打开二进制查看器，再调用 `MatView()`、`VecView()` 等函数。输入二进制对象的对应例程以 `XXXLoad()` 命名。矩阵和向量的二进制输入分别由以下例程处理：

```
MatLoad(Mat newmat, PetscViewer viewer);
VecLoad(Vec newvec, PetscViewer viewer);
```

如果查看器所用的通信器包含多个进程，这些例程会生成并行矩阵和向量。矩阵和向量的具体格式由选项数据库决定；详情请参阅相应的手册页。

对于存储在磁盘上的矩阵，可以通过可选文件 `matrixfilename.info` 提供矩阵数据的附加信息；其中 `matrixfilename` 是矩阵文件的名称。该文件的格式与 `.petscrc` 文件相同，目前可以包含以下内容：

```none
-matload_block_size <bs>
```

块大小指定将矩阵读入面向块的数据结构（例如 `MATMPIBAIJ`）时所用的块大小。对角线信息 `s1,s2,s3,...` 指明矩阵中哪些（块）对角线上含有非零值。使用二进制查看器调用 `VecView()` 或 `MatView()` 时，会自动创建信息文件。因此，若使用 `MatView()` 保存矩阵时指定了块大小，之后对该文件调用 `MatLoad()` 时便会自动采用所保存的块大小。

(sec_viewfromoptions)=

### 通过选项查看对象

使用命令行选项查看 PETSc 对象尤其方便。所有形式为 `-xxx_view` 的选项都接受以冒号（`:`）分隔的复合参数，用于指定查看器类型、输出格式和/或输出目标（如文件名或套接字，视情况而定）。例如，要快速将矩阵导出为二进制文件，可使用 `-mat_view binary:matrix.out`；要输出为 MATLAB 兼容的 ASCII 文件，可使用
`-mat_view ascii:matrix.m:ascii_matlab`。完整说明请参阅
`PetscOptionsCreateViewer()` 手册页；此外，`XXXViewFromOptions()` 手册页（例如
`PetscDrawSetFromOptions()`）还介绍了许多其他实用的命令行选项。

### 使用查看器检查负载不均衡

使用 `PETSC_VIEWER_LOAD_BALANCE` 格式的 `PetscViewer`，可以显示某些对象的简单负载不均衡指标。例如，运行

```none
-n 4 ./ex32 -ksp_view_mat ::load_balance
```

会显示

```none
Nonzeros: Min 162  avg 168  max 174
```

这表示某个进程的矩阵非零项数为 162，各进程的非零项数平均为 168，最多为 174。对于向量，也可以用类似方法查看负载均衡情况，例如运行：

```none
-n 4 ./ex32 -ksp_view_rhs ::load_balance
```

在程序中也可以通过调用相应对象的查看器，并将查看器格式设为 `PETSC_VIEWER_LOAD_BALANCE`，来测量负载均衡情况。

(sec_saws)=

## 在 PETSc 中使用 SAWs

科学应用 Web 服务器 SAWs [^saws] 可通过浏览器或模型上下文协议（MCP）客户端监控正在运行的 PETSc 应用程序。要使用 SAWs，必须在配置 PETSc 时指定 `--download-saws`。可使用以下选项：

- `-saws_options`      - 设置 PETSc 选项数据库中的值（仅适用于单进程运行）
- `-stack_view saws`   - 监控 PETSc 当前所在的栈帧；刷新页面可查看新的位置
- `-ksp_monitor_saws`  - 监控 `KSP` 迭代
- `-snes_monitor_saws` - 监控 `SNES` 迭代
- `-xxx_view saws`     - 使用 SAWs 查看任意 PETSc 对象，例如 `-snes_view saws`
- `-ksp_saws_block`    - 在 `KSPSolve()` 结束时阻塞程序，使其不会退出，以便继续使用 SAWs 查看 `KSP` 对象
- `-snes_saws_block`   - 在 `SNESSolve()` 结束时阻塞程序，使其不会退出，以便继续使用 SAWs 查看 `SNES` 对象
- `-ts_saws_block`     - 在 `TSSolve()` 结束时阻塞程序，使其不会退出，以便继续使用 SAWs 查看 `TS` 对象

用于控制 SAWs 行为的选项包括：

- `-saws_log filename`       - 将所有 SAWs 操作记录到文件中
- `-saws_https certfile`     - 使用带证书的 HTTPS 代替 HTTP
- `-saws_port_auto_select`   - 让 SAWs 选择端口号而不是使用 8080。端口号将打印到屏幕上的相应 URL 中
- `-saws_port port`          - 使用 `port` 代替 8080
- `-saws_root rootdirectory` - SAWs 浏览器将具有读取权限的本地目录
- `-saws_local`              - 使用本地文件系统获取 SAWs javascript 文件（它们必须位于 `rootdirectory/js` 中）

如果 PETSc 程序启动时出现错误 `Error in SAWs_Initialize() 11`，可能是因为端口已被占用。请改用 `-saws_port_auto_select` 或 `-saws_port port` 选项重试。

要在浏览器中访问信息，请打开 `http://hostname:8080`，例如 `http://localhost:8080`。

要访问 MCP 服务器，请使用 URL `http://hostname:8080/mcp`。

运行 `src/snes/tutorials/ex19`，即可完整测试 MCP 服务器功能：

```
./ex19 -snes_view saws -snes_saws_block
```

然后，在克隆的 [petsc_mcp_servers](https://gitlab.com/petsc/petsc_mcp_servers) 仓库中运行：

```
python petsc_mcp_client.py --url http://hostname:8080/mcp get
```

此命令将打印 SAWs 发布的信息。

另请参阅以下手册页：`PetscSAWsBlock()`、
`PetscObjectSAWsTakeAccess()`、`PetscObjectSAWsGrantAccess()`、
`PetscObjectSAWsSetBlock()`、`PetscStackSAWsGrantAccess()`、
`PetscStackSAWsTakeAccess()`、`KSPMonitorSAWs()` 和
`SNESMonitorSAWs()`。

(sec_debugging)=

## 调试

PETSc 程序可以使用以下两种选项之一进行调试。

- `-start_in_debugger [(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` —— 在调试器中启动所有进程
- `-on_error_attach_debugger [(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` —— 仅在发生错误时启动调试器

通常不能像调试普通程序那样，在调试器中直接启动 MPI 程序；这样做会导致程序无法建立 MPI 通信，也无法启动远程进程。

在 Linux 系统上，默认使用 GNU 调试器 `gdb`；在 macOS 系统上，默认使用 `lldb`。

默认情况下，调试器会在新的 xterm 窗口中启动（macOS 上则使用 Apple Terminal），以便为每个进程分别运行调试器；使用 `noxterm` 选项时除外。为处理 MPI 启动阶段，需要在调试器中执行 `cont` 命令以继续运行程序。若要通过调试器重新运行程序，必须先终止当前作业，再重新启动进程；调试器中的常规 `run` 命令无法正确处理 MPI 启动，因此不要使用。并非所有调试器都能在所有机器上正常工作，可能需要尝试不同的调试器。

使用以下选项可以指定要调试的进程子集；其余进程将不通过调试器运行：

```none
-debugger_ranks rank1,rank2,...
```

只需列出要在调试器中运行的进程秩。

(sec_errors)=

## 错误处理

PETSc 通过例程 `PetscError()` 处理错误。该例程会检查错误处理程序栈，并调用栈顶的处理程序。如果栈为空，则使用 `PetscTraceBackErrorHandler()`，尝试打印回溯信息。可以使用以下方式将新的错误处理程序压入栈中：

```
PetscPushErrorHandler(PetscErrorCode (*HandlerFunction)(int line, char *dir, char *file, char *message, int number, void*), void *HandlerContext)
```

`HandlerFunction()` 的参数依次为：发生错误的行号、检测到错误的文件、该文件所在的目录、错误消息、错误编号以及 `HandlerContext`。例程

```
PetscPopErrorHandler()
```

会移除栈顶的错误处理程序并将其丢弃。

除 `PetscTraceBackErrorHandler()` 外，PETSc 还提供另外两个错误处理程序：

```
PetscAbortErrorHandler()
PetscAttachDebuggerErrorHandler()
```

遇到错误时，`PetscAbortErrorHandler()` 会调用 abort；检测到错误时，`PetscAttachDebuggerErrorHandler()` 会将调试器附加到正在运行的进程。运行时可以通过选项 `-on_error_abort` 或 `-on_error_attach_debugger [noxterm,][(gdb|lldb)]` `[-display DISPLAY]` 设置错误处理方式。

使用以下选项可以跟踪所有 PETSc 调用。这有助于在不使用调试器的情况下，确定程序卡在何处：

```none
-log_trace [filename]
```

其中 `filename` 是可选参数。默认情况下，跟踪信息会输出到屏幕。也可以调用 `PetscLogTraceBegin(FILE*)` 设置跟踪。

也可以使用以下命令设置信号处理程序：

```
PetscPushSignalHandler(PetscErrorCode (*Handler)(int, PetscCtx), PetscCtx ctx);
```

默认处理程序 `PetscSignalHandlerDefault()` 会调用 `PetscError()`，然后终止程序。通常，PETSc 中出现信号意味着发生了灾难性故障。用户提供的错误处理程序通常只应在退出前尝试清理。默认情况下，所有 PETSc 程序都会在 `PetscInitialize()` 中启用 PETSc 默认信号处理程序。要禁用它，可以使用选项 `-no_signal_handler`。该选项可以通过命令行、~./petscrc 文件或以下调用指定：

```
PetscCall(PetscOptionsSetValue(NULL, "-no_signal_handler", "true"));
```

每次调用 `PetscPushSignalHandler()` 时，都会保存被替换的信号处理程序，包括用户通过 `signal()` 或 `sigaction()` 直接设置的处理程序，以及加载器或其他库设置的处理程序。调用 `PetscPopSignalHandler()` 可恢复这些处理程序。

某些 Fortran 编译器或加载器默认会在发生段错误时打印 Fortran 调用栈回溯。这是因为它们会在程序启动时设置一个特殊的信号处理程序。此功能无需启动调试器即可辅助调试。如果调用了 `PetscPushSignalHandler()`，就不会打印此回溯。因此，如果需要 Fortran 调用栈回溯，应在调用 `PetscInitialize()` **之前**加入以下代码：

```
PetscCallA(PetscOptionsSetValue(PETSC_NULL_OPTIONS,"-no_signal_handler","true",ierr))
```

并将其置于调用 `PetscInitialize()` 之前。这样可避免 PETSc 默认启用信号处理器。

浮点异常由单独的处理机制处理。选项 `-fp_trap` 可在运行时启用浮点陷阱；程序中也可调用例程

```
PetscFPTrapPush(PetscFPTrap flag);
```

可在程序中使用。`flag` 取值为 `PETSC_FP_TRAP_ON` 时表示捕获浮点异常；取值为 `PETSC_FP_TRAP_OFF`（默认值）时表示忽略浮点异常。

```
PetscFPTrapPop(void);
```

应调用它，以恢复调用 `PetscFPTrapPush()` 之前的浮点异常处理方式。

PETSc 使用一组轻量级宏处理错误。这些宏在 PETSc 库中广泛使用，应用程序也可以使用。首次检测到错误时，应调用以下宏报告错误：

```
SETERRQ(MPI_Comm comm, PetscErrorCode flag, char *message);
```

用户应检查所有 PETSc 例程（以及可能的用户自定义例程）的返回码，可使用

```
PetscCall(PetscRoutine(...));
```

同样，所有内存分配都应检查是否成功，可使用

```
PetscCall(PetscMalloc1(n, &ptr));
```

如果用户的所有库和程序都遵循这一做法，默认情况下，任何错误都会生成一份清晰的回溯，指出错误发生的位置。

注意，宏 `PETSC_FUNCTION_NAME` 用于在错误回溯中记录例程名称。应用程序代码通常无需直接处理此宏。不过，如果用户定义的例程可能调用 `SETERRQ()` 或 `PetscCall()`，也可以在每个此类例程前设置该宏，以利用这一功能。下面是一个简单示例。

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

## 复数

PETSc 支持在 C、C++ 和 Fortran 编写的应用程序中使用复数。为此，可以使用 C99 的 `complex` 类型，也可以使用 PETSc 库的 C++ 版本；在这些版本中，基本的“标量”数据类型 `PetscScalar` 定义为 `complex`（对于使用模板化复数类库的机器，则定义为 `complex<double>`）。要使用复数，运行 `configure` 时应添加选项 `--with-scalar-type=complex`。{doc}`安装说明 </install/index>` 详细介绍了 PETSc 的安装方法。可以通过 `--with-clanguage=c`（默认值）使用 C99 复数类型，也可以通过 `--with-clanguage=c++` 使用 C++ 复数类型 [^cxx-note]。

PETSc 库的每种配置都存储在独立目录中，目录路径为 `$PETSC_DIR/$PETSC_ARCH`，具体取决于目标体系结构。因此，复数版库与实数版库分别存放。使用 PETSc 的复数版本时，*所有* 向量和矩阵元素都按复数处理，即使它们的虚部为零。虽然使用复数版 PETSc 时也可以只使用复数的实部，但如果代码 *仅* 处理实数，为获得最佳效率，应使用 PETSc 的实数版本。

程序
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex11.c.html">KSP 教程 ex11</a>
求解一个系数矩阵为复数的线性方程组。对应的 Fortran 程序是
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex11f.F90.html">KSP 教程 ex11f</a>。

## 并行通信

在消息传递环境中使用 PETSc 时，所有通信都通过 MPI（消息传递接口标准 {cite}`mpi-final`）完成。任何包含 `petscsys.h`（或其他 PETSc 头文件）的文件都可以直接调用 MPI 例程。

(sec_graphics)=

## 图形

PETSc 图形库并非旨在与高质量图形软件竞争，而是为了便于在 PETSc 程序中交互式使用。我们建议用户使用专业图形软件生成可用于出版的图形。如果用户希望将某些软件包接入 PETSc，可发送邮件至 [petsc-maint@mcs.anl.gov](mailto:petsc-maint@mcs.anl.gov)；我们会评估是否适合为其提供直接接口。

### 将窗口用作 PetscViewer

要绘制矩阵、向量等预定义的 PETSc 对象，可以先使用以下命令创建一个查看器：

```
PetscViewerDrawOpen(MPI_Comm comm, char *display, char *title, int x, int y, int w, int h, PetscViewer *viewer);
```

该查看器可以传递给任何 `XXXView()` 例程。也可以使用命令行选项快速指定查看器格式，包括基于 `PetscDraw` 的格式；参见 {any}`sec_viewfromoptions`。

要直接在查看器中绘图，必须使用以下命令获取 `PetscDraw` 对象：

```
PetscViewerDrawGetDraw(PetscViewer viewer, PetscDraw *draw);
```

然后可以对 `draw` 对象调用任何 `PetscDrawXXX()` 命令。若以这种方式获取 `draw` 对象，就不应调用下文介绍的 `PetscDrawOpenX()` 命令。

预定义的查看器 `PETSC_VIEWER_DRAW_WORLD` 和
`PETSC_VIEWER_DRAW_SELF` 可随时使用。首次使用时，系统会创建相应的窗口。

可以通过 `PetscDrawSetType()` 选择 SDL3、TikZ 等格式的实现，例如使用 `-draw_type sdl3`。PETSc 还可以生成影片；参见 `PetscDrawSetSaveMovie()`。也可以通过命令行选项设置相关参数；参见 `PetscDrawSetFromOptions()` 手册页。

默认情况下，PETSc 绘图工具使用私有颜色映射，以避免外部程序更改颜色映射后导致等高线图的颜色选择不佳。不过，鼠标在 PETSc 窗口与其他窗口之间移动时，颜色可能会闪烁。也可以通过选项 `-draw_x_shared_colormap` 使用共享颜色映射。

### 简单绘图（PetscDraw）

使用默认格式时，可以通过以下命令在 X11 窗口系统中直接打开一个不与查看器关联的窗口：

```
PetscDrawCreate(MPI_Comm comm, char *display, char *title, int x, int y, int w, int h, PetscDraw *win);
PetscDrawSetFromOptions(win);
```

所有绘图例程都在窗口的坐标系和视口内执行。默认绘图坐标范围为 `(0,0)` 到 `(1,1)`，其中 `(0,0)` 表示窗口的左下角。应用程序可以使用以下命令更改窗口坐标：

```
PetscDrawSetCoordinates(PetscDraw win, PetscReal xl, PetscReal yl, PetscReal xr, PetscReal yr);
```

默认情况下，图形绘制在整个窗口内。要将绘图限制在窗口的某个区域，可以使用以下命令：

```
PetscDrawSetViewPort(PetscDraw win, PetscReal xl, PetscReal yl, PetscReal xr, PetscReal yr);
```

这些参数指定绘图区域占窗口的比例，并且必须满足
$0 \leq {\tt xl} \leq {\tt xr} \leq 1$ 和
$0 \leq {\tt yl} \leq {\tt yr} \leq 1.$

使用以下命令绘制直线：

```
PetscDrawLine(PetscDraw win, PetscReal xl, PetscReal yl, PetscReal xr, PetscReal yr, int cl);
```

参数 `cl` 指定线条颜色，其值为 0 到 255 之间的整数。预定义颜色列表见 `include/petscdraw.h`，其中包括 `PETSC_DRAW_BLACK`、`PETSC_DRAW_RED`、`PETSC_DRAW_BLUE` 等。

要确保所有图形都已实际显示，请使用以下命令：

```
PetscDrawFlush(PetscDraw win);
```

使用双缓冲显示时，可通过以下命令启用：

```
PetscDrawSetDoubleBuffer(PetscDraw win);
```

*所有*进程必须调用

```
PetscDrawFlush(PetscDraw win);
```

要交换缓冲区，*所有*进程都必须调用

从选项数据库中可以通过 `-draw_pause` `n` 指定暂停时间。每次调用 `PetscDrawPause()` 时，PETSc 应用程序都会暂停 `n` 秒。若设为 `-1`，应用程序将暂停，直到收到用户的鼠标输入。

可以使用以下命令绘制文本

```
PetscDrawString(PetscDraw win, PetscReal x, PetscReal y, int color, char *text);
PetscDrawStringVertical(PetscDraw win, PetscReal x, PetscReal y, int color, const char *text);
PetscDrawStringCentered(PetscDraw win, PetscReal x, PetscReal y, int color, const char *text);
PetscDrawStringBoxed(PetscDraw draw, PetscReal sxl, PetscReal syl, int sc, int bc, const char text[], PetscReal *w, PetscReal *h);
```

可以使用以下命令设置文本字体大小，也可以查询字体大小

```
PetscDrawStringSetSize(PetscDraw win, PetscReal width, PetscReal height);
PetscDrawStringGetSize(PetscDraw win, PetscReal *width, PetscReal *height);
```

### 线图

PETSc 提供了一组用于绘制简单二维图形的例程。这些以 `PetscDrawAxisDraw()` 开头的例程通常无需由应用程序直接调用；应用程序一般使用线图例程绘制简单的线图。如 {ref}`下方列表 <listing_draw_test_ex3>` 所示，创建线图的命令如下：

```
PetscDrawLGCreate(PetscDraw win, PetscInt ncurves, PetscDrawLG *ctx);
```

参数 `ncurves` 指定要绘制的曲线数。使用以下命令可向各条曲线添加点：

```
PetscDrawLGAddPoint(PetscDrawLG ctx, PetscReal *x, PetscReal *y);
```

参数 `x` 和 `y` 分别是数组，包含各条曲线下一个点的横坐标和纵坐标。可使用以下命令一次为每条曲线添加多个点：

```
PetscDrawLGAddPoints(PetscDrawLG ctx, PetscInt n, PetscReal **x, PetscReal **y);
```

使用以下命令绘制或重绘折线图：

```
PetscDrawLGDraw(PetscDrawLG ctx);
```

不再需要折线图时，可使用以下命令将其销毁：

```
PetscDrawLGDestroy(PetscDrawLG *ctx);
```

要绘制新的曲线，可使用以下命令重置折线图：

```
PetscDrawLGReset(PetscDrawLG ctx);
```

折线图会自动确定两个坐标轴的显示范围。用户可使用以下命令修改默认范围：

```
PetscDrawLGSetLimits(PetscDrawLG ctx, PetscReal xmin, PetscReal xmax, PetscReal ymin, PetscReal ymax);
```

还可以调整坐标轴的显示方式并添加标签。首先，使用以下命令获取坐标轴上下文：

```
PetscDrawLGGetAxis(PetscDrawLG ctx, PetscDrawAxis *axis);
```

可分别使用以下命令设置坐标轴及刻度线的颜色、文本颜色，以及坐标轴标签：

```
PetscDrawAxisSetColors(PetscDrawAxis axis, int axis_lines, int ticks, int text);
PetscDrawAxisSetLabels(PetscDrawAxis axis, char *top, char *x, char *y);
```

使用选项 `-nox` 可以关闭所有图形功能。启用此选项后，程序不会打开任何窗口，也不会执行绘图操作。在图形开销过大时运行大型作业，或进行计时测试时，这一选项很有用。

完整示例见<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/classes/draw/tests/ex3.c.html">绘图测试 ex3</a>。

(listing_draw_test_ex3)=

:::{admonition} 清单：`src/classes/draw/tests/ex3.c`
:name: snes-ex1

```{literalinclude} /../src/sys/classes/draw/tests/ex3.c
:end-before: /*TEST
```
:::

### 图形化收敛监视器

线性和非线性求解器都提供了默认例程，可用图形方式监视迭代方法的收敛情况。可在命令行中分别通过 `-ksp_monitor draw::draw_lg` 和
`-snes_monitor draw::draw_lg` 启用。另请参见
{any}`sec_kspmonitor` 和 {any}`sec_snesmonitor`。

### 在编译时禁用图形功能

要禁用所有基于 X Window 的图形功能，请在运行 `configure` 时添加选项 `--with-x=0`。

(sec_developer_environments)=

# 开发环境

大多数编辑器或集成开发环境的代码风格设置都在 `.editorconfig` 文件中通过 [EditorConfig](https://editorconfig.org) 定义。

## Emacs 用户

许多 PETSc 开发者使用 Emacs。它既可用作简单的文本编辑器，也可作为功能完备的开发环境。若要打造更集成的开发环境，我们建议将 [lsp-mode](https://emacs-lsp.github.io/lsp-mode/)（或 [eglot](https://github.com/joaotavora/eglot)）与 [clangd](https://clangd.llvm.org/) 配合使用。要让 clangd 获取编译标志，最方便的做法是安装 [Bear](https://github.com/rizsotto/Bear)（名称源自“build ear”），然后运行：

```
bear make -B
```

该命令会完整重建 PETSc（`-B`），并将编译命令写入 `compile_commands.json`，供 clangd 自动读取。构建示例或自己的项目时，也可以采用同样的方法。任何支持 clangd 的编辑器（包括 VS Code 和 Vim）都可以使用这份编译命令数据库。若在 Emacs 中将 lsp-mode 与 [flycheck](https://www.flycheck.org/en/latest/) 配合使用，还可以获得实时反馈和语法检查，以及 clangd 提供的重构工具。

在较新版本的 Emacs 中，安装软件包最简单的方法是打开“Options”菜单，然后选择“Manage Emacs Packages”。

### 标签索引

有时需要在多个项目之间交叉查找标签。无论是否使用 lsp-mode，都可以安装 [GNU Global](https://www.gnu.org/software/global/)（安装 `gtags`），以便在所有正在处理或浏览的项目中反向查找符号，例如查找某个函数的所有调用位置。运行 `make allgtags`（在 `$PETSC_DIR` 目录下）即可生成 PETSc 的标签索引。也可以运行类似下面的命令，为多个项目生成标签索引：

```none
find $PETSC_DIR/{include,src,tutorials,$PETSC_ARCH/include} any/other/paths \
   -regex '.*\.\(cc\|hh\|cpp\|cxx\|C\|hpp\|c\|h\|cu\)$' \
   | grep -v ftn-auto | gtags -f -
```

在主目录或存放源代码的其他目录中运行上述命令。如果要进行大量修改，可以将其设为定时任务，或创建便于执行的别名，以便随时更新索引。然后将以下内容添加到 `~/.emacs`，启用 gtags 并设置快捷键。

```emacs
(when (require 'gtags)
  (global-set-key (kbd "C-c f") 'gtags-find-file)
  (global-set-key (kbd "C-c .") 'gtags-find-tag)
  (global-set-key (kbd "C-c r") 'gtags-find-rtag)
  (global-set-key (kbd "C-c ,") 'gtags-pop-stack))
(add-hook 'c-mode-common-hook
          '(lambda () (gtags-mode t))) ; Or add to existing hook
```

GNU Global（`gtags`）之外，还有一种更简单的方案，无需安装额外软件包：使用 Emacs 内置的 `etags` 功能。首先，在 PETSc 主目录下运行 `make etags`，生成 `$PETSC_DIR/TAGS` 文件；然后在 Emacs 中运行

```none
M-x visit-tags-table
```

其中，`M` 表示 Emacs 的 Meta 键。输入 `TAGS` 文件的路径后，执行 `M-.` 即可跳转到指定 PETSc 函数定义所在的文件和行。要搜索 PETSc 文件中的字符串，可执行 `M-x tags-search`；要跳转到下一个匹配位置，执行 `M-,`。

## VS Code 用户

[VS Code](https://code.visualstudio.com/)（不同于下文介绍的 {ref}`sec_visual_studio`）是一款开源编辑器，拥有丰富的扩展生态。它与 clangd [集成良好](https://marketplace.visualstudio.com/items?itemName=llvm-vs-code-extensions.vscode-clangd)，并会自动读取 `compile_commands.json`。该文件可通过 `bear make -B` 等命令生成（见 {ref}`sec_developer_environments`）。如果你尚未习惯使用某款特定的代码编辑器，不妨试试 VS Code。

## Vi 和 Vim 用户

本节介绍一些适用于 PETSc 开发的 Vim 命令。可将 Vim 配置写入 PETSc 顶层目录下的 `.vimrc` 文件，Vim 会自动加载该文件。

Vim 支持自定义键映射：以冒号开头的“命令模式”命令（如 `:help`）都可以映射到“普通模式”下的快捷键序列。大多数 Vim 用户会为常用命令设置此类快捷键。

关于 clangd 的配置方法，见上文 {ref}`sec_developer_environments`。配置后，clangd 可提供集成开发环境功能。

### 标签

`tags` 功能可用于快速、高效地搜索 PETSc 文件。使用前，先检查 `$PETSC_DIR/CTAGS` 文件是否存在。如果不存在，请在 PETSc 主目录下运行 `make etags` 生成该文件。生成后，在 `$PETSC_DIR` 目录中启动 Vi/Vim，并执行以下命令：

```none
:set tags=CTAGS
```

在 `$PETSC_DIR` 目录中执行上述命令，将标签文件设为 `CTAGS`。执行 `:tag functionname` 后，Vi/Vim 会在当前窗口中打开指定 PETSc 函数定义所在的文件，并跳转到相应行。执行 `<Ctrl-o>` 可返回之前的位置。

执行 `:stag functionname` 会拆分当前窗口，并在其中一个窗格中打开该函数定义所在的文件并跳转到相应行。有些人更喜欢这种方式，因为这样更便于对照函数定义。

### Cscope 与 gtags

Vim 还可以使用 `cscope` 工具浏览源代码。与基本的 `tags` 功能相比，`cscope` 的一项实用优势是可以查找符号的引用，而不仅是定义，这在重构代码时很有帮助。运行以下命令：

```none
:cs find s functionname
```

该命令会列出 PETSc 中调用此函数的位置。选择其中一项后，Vim 会打开相应文件并跳转到对应行。使用变体 `:scs find s functionname` 也能实现同样的功能，但会像 `stag` 一样拆分窗口。

PETSc 的 makefile 没有提供构建 cscope 数据库的命令。不过，GNU Global 与 cscope 兼容：运行 `make allgtags` 生成 gtags 数据库，然后执行以下命令：

```none
:set csprg=gtags-cscope
:cs add GTAGS
```

### Quickfix 窗口

构建库并检查错误或警告时，无需退出 Vim。运行 `:make` 即可在 Vim 中执行 make 命令，并将错误和警告收集到 quickfix 窗口中。将光标移到其中一条错误或警告上并按 `<Enter>`，主窗口就会跳转到相应文件的对应行。以下命令可过滤 PETSc 的 make 输出中可能会干扰 quickfix 窗口的内容：

```none
:set efm^=%-GStarting\ make\ run\ on\ %.%#
:set efm^=%-GMachine\ characteristics:\ %.%#
:set efm^=%-G#define\ PETSC%.%#
```

### 自动补全与代码片段

在使用 PETSc 时，自动补全较长的函数名会很有帮助。如果有 tags 文件，输入一个单词的开头后按 `<Ctrl-N>`，即可调出候选补全列表，再按 `<Tab>` 选择所需项。

还可以通过 Vim 外部插件实现更强大的自动补全，例如补全结构体成员名称。可用的插件包括 [SuperTab](https://github.com/ervandew/supertab)、[VimCompletesMe](https://github.com/ackyshake/VimCompletesMe) 和 [YouCompleteMe](https://github.com/ycm-core/YouCompleteMe)。

同样，也可以安装插件来插入 PETSc 编程中常用的样板代码片段。例如，[UltiSnips](https://github.com/sirver/UltiSnips) 就是此类工具。

### Vim 的 LSP

有几个插件可提供与 Emacs `lsp-mode` 类似的功能。上文提到的 YouCompleteMe 是其中之一，另一个常用插件是 [ale](https://github.com/dense-analysis/ale)。这些插件可以检查语法错误、在后台检查编译错误，还提供强大的代码重构工具。与 `lsp-mode` 一样，它们也依赖编译数据库，因此还应运行 `bear -- make -B` 来生成 `compile_commands.json`。

更多 Vi/Vim 选项请参阅[在线教程](http://www.yolinux.com/TUTORIALS/LinuxTutorialAdvanced_vi.html)。

## Eclipse 用户

如果您希望在 Eclipse 中开发使用 PETSc 的代码，或在 Eclipse 中开发 PETSc，并且熟悉如何在 Eclipse 中建立索引和构建库，请通过 [petsc-dev@mcs.anl.gov](mailto:petsc-dev@mcs.anl.gov) 联系我们。

下面介绍一种在 Eclipse 中为 PETSc 建立索引并构建库的方法。

1. 选择“File$\rightarrow$Import$\rightarrow$Git$\rightarrow$Projects from Git”。在接下来的两个面板中，您可以添加已有的本地仓库，也可以提供 URL 从 GitLab 下载 PETSc。大多数 Eclipse 发行版都自带 Git 支持；如果没有，请安装 EGit 插件。导入项目时，选择“Import as general project”向导。
2. 右键单击项目（或从顶部的“File”菜单中选择），然后选择“New $\rightarrow$ Convert to a C/C++ Project (Adds C/C++ Nature)”。在设置窗口中，选择“C Project”，并将项目类型设为“Shared Library”。
3. 右键单击 C 项目，打开“Properties”面板。在“C/C++ Build $\rightarrow$ Builder Settings”下，将 Build directory 设为 `$PETSC_DIR`，并确保未选中“Generate Makefiles automatically”。在“C/C++ General$\rightarrow$Paths and Symbols”下，将 PETSc 路径添加到“Includes”中。

> ```none
>      $PETSC_DIR/include
>      $PETSC_DIR/$PETSC_ARCH/include
>
> 在“C/C++ General\ :math:`\rightarrow`\ index”部分，选择
> “Use active build configuration”。
> ```

1. 在 Eclipse 外按常规方式配置 PETSc，生成 makefile，然后在 Eclipse 中构建项目。Eclipse 会解析源代码。

如果从 Mac OS X 的 Dock 启动 Eclipse，`.bashrc` 不会被加载（这是 OS X 出于安全原因所致的已知行为）。如果你在 `.bashrc` 中设置了环境变量 `$PETSC_DIR` 和 `$PETSC_ARCH`，就会因此遇到问题。有关通过替换可执行文件来解决此问题的方法，请参阅
`` `/questions/829749/launch-mac-eclipse-with-environment-variables-set `` \</questions/829749/launch-mac-eclipse-with-environment-variables-set>\`\_\_。
或者，也可以在“Properties $\rightarrow$ C/C++ Build $\rightarrow$ Environment”中手动添加 `$PETSC_DIR` 和 `$PETSC_ARCH`。

要让 Eclipse 项目使用 PETSc 头文件进行编译，并链接 PETSc 库，一位 PETSc 用户建议按以下步骤操作。

1. 右键单击 C 项目，选择“Properties $\rightarrow$ C/C++ Build $\rightarrow$ Settings”。
2. 窗口右侧会显示各种设置选项。选择“Includes”，并添加所需的 PETSc 路径：

```none
$PETSC_DIR/include
$PETSC_DIR/$PETSC_ARCH/include
```

1. 在“Linker”标题下选择“Libraries”，并设置库搜索路径：

```none
   $PETSC_DIR/$PETSC_ARCH/lib
```

并添加所需的库，例如：

```none
m, petsc, stdc++, mpichxx, mpich, lapack, blas, gfortran, dl, rt,gcc_s, pthread, X11
```

另一位 PETSc 用户提供了以下步骤，用于为 PETSc 建立 Eclipse 索引，供自己的代码使用，而不必将 PETSc 源代码编译进项目：

1. 在用户项目的源代码目录中，创建一个指向 PETSc `src/` 目录的符号链接。
2. 刷新 Eclipse 中的项目资源管理器，使其识别该符号链接。
3. 在项目资源管理器中右键单击该项目，选择“Index $\rightarrow$ Rebuild”。此时应已完成索引构建。
4. 在项目资源管理器中右键单击 PETSc 符号链接，选择“Exclude from build...”，确保 Eclipse 不会尝试将 PETSc 与项目一起编译。

有关在基于 PETSc 的应用程序中使用 Eclipse 的更多示例，请参阅 LaMEM 文档 [^lamem]。

## Qt Creator 用户

以下信息由 Mohammad Mirzadeh 提供。Qt Creator IDE 是 Qt SDK 的一部分，旨在支持使用 C++ 进行跨平台 GUI 编程。Qt Creator 可按 GPL v3、LGPL v2 或商业许可获取，既可随 Qt SDK 一同安装，也可单独安装。它支持通过跨平台构建系统 `qmake` 和 CMake 自动生成 makefile，也支持导入基于现有 makefile（包括手动编写的 makefile）的项目。Qt Creator 提供图形化调试器，可使用 GDB、LLDB（Linux 和 OS X）或 Microsoft CDB（Microsoft Windows）作为后端。它还集成了 Valgrind 的 “memcheck” 和 “callgrind” 工具，可用于检测内存泄漏和分析代码性能。Qt Creator 内置支持多种版本控制系统，包括 git、mercurial 和 subversion。此外，它还提供代码自动补全、函数查找和代码重构工具，便于浏览源文件、查找相关函数，并在整个项目中重构代码。

### 创建项目

在 Qt Creator 中使用 `qmake` 时，需要提供一个 `.pro` 文件。该配置文件用于指定构建和编译选项以及源文件的位置。可以先创建一个空白的 `.pro` 文件，再根据需要填写配置项。例如：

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

此示例中的关键字包括：

- `TARGET`：指定应用程序可执行文件的名称。
- `INCLUDEPATH`：指定编译所需头文件的搜索路径。它相当于传递给编译器的 `-I \$\$INCLUDEPATH` 标志。这里应包含应用程序自身的头文件，以及 PETSc 相关头文件；后者可通过运行 `make getincludedirs` 获取。
- `LIBS`：指定与应用程序链接所需的外部库。要获取 PETSc 的链接库，可运行 `make getlinklibs`。
- `CONFIG`：指定 `qmake` 使用的配置选项。此处的 `link_pkgconfig` 会指示 `qmake` 使用 `pkgconfig` 解析 `INCLUDEPATH` 和 `LIBS` 变量。
- `PKGCONFIG`：指定要传递给 `pkgconfig` 的配置文件名称（即 `.pc` 文件；此处为 `petsc.pc`）。要使用此功能，必须确保 `petsc.pc` 位于 `pkgconfig` 的搜索路径中；可能需要调整环境变量 `PKG_CONFIG_PATH`。详情请参阅 [Qt Creator 文档](https://doc.qt.io/qtcreator/creator-build-settings.html)。
- `QMAKE_CC` 和 `QMAKE_CXX`：指定要使用的 C/C++ 编译器。
- `QMAKE_LINK`：指定要使用的链接器；编译 C++ 项目时需要设置此项。
- `QMAKE_CFLAGS`、`QMAKE_CXXFLAGS` 和 `QMAKE_LFLAGS`：分别设置相应的编译和链接标志。
- `SOURCES`：列出要编译的源文件。
- `HEADERS`：列出应用程序所需的头文件。
- `OTHER_FILES`：列出要包含的其他文件（可以是源文件、头文件或其他类型的文件）。请注意，列在此项下的文件不会参与编译。

可以在 `.pro` 文件中添加更多选项；详见
<https://doc.qt.io/qt-5/qmake-project-files.html>。生成 `.pro` 文件后，用户只需在 Qt Creator 中打开即可。打开后，可以选择创建调试版或发布版构建，并在两者之间切换。有关 Qt Creator 界面及 IDE 高级功能的更多信息，请参阅 <https://www.qt.io/qt-features-libraries-apis-tools-and-ide/>。

(sec_visual_studio)=

## Visual Studio 用户

要在 Microsoft Visual Studio 中使用 PETSc，需先使用相应的 makefile 编译一个 PETSc 示例，然后将该构建所用的所有编译器和链接器选项，按 Visual Studio 项目设置要求的格式填入项目文件。

## Xcode IDE 用户

关于在 macOS 上使用标准 Unix 命令行工具进行开发，请参见 {any}`doc_macos_install`。以下内容仅适用于计划在 Xcode IDE 中编写代码的用户。

### 用于 macOS 应用程序的 Apple Xcode IDE

按照 `$PETSC_DIR/systems/Apple/OSX/bin/makeall` 中的说明，构建可在 Xcode 中使用的 PETSc 框架和文档。

随后，你可以像使用其他 Apple 框架一样使用 PETSc 框架 `$PETSC_DIR/arch-osx/PETSc.framework`。示例见 `$PETSC_DIR/systems/Apple/OSX/examples`。在 Xcode 中，PETSc 和 MPI 函数均应支持函数名自动补全等功能。你还必须链接 Apple 的 `Accelerate.framework`。

### 用于 iPhone/iPad iOS 应用程序的 Apple Xcode IDE

按照
`$PETSC_DIR/systems/Apple/iOS/bin/iosbuilder.py` 中的说明，构建可在 iPhone/iPad 上使用的 PETSc 库。

随后，你可以像使用其他 Apple 库一样，在 iOS Xcode 项目中使用 PETSc 静态库 `$PETSC_DIR/arch-osx/libPETSc.a`。示例见 `$PETSC_DIR/systems/Apple/iOS/examples`。你还必须链接 Apple 的 `Accelerate.framework`。

该过程的详细介绍见[《高性能代码迁移到 Android 和 iOS 的技术比较》](https://www.researchgate.net/publication/308973080_Comparison_of_Migration_Techniques_for_High-Performance_Code_to_Android_and_iOS)。

对于 Android，必须将独立的 bin 目录添加到 PATH 中，以便找到编译器。

自 2017 年以来，PETSc 的安装过程尚未在 iOS 或 Android 上经过测试。

```{rubric} 脚注
```

[^saws]: [SAWs on GitLab](https://gitlab.com/petsc/saws)

[^cxx-note]: 将 PETSc 与 C++ 一起使用时，无需启用此选项

[^lamem]: 请参见 <https://bitbucket.org/bkaus/lamem> 中的 `doc/` 目录

[^json]: JSON 是 YAML 的子集
