(ch_matlab)=

# 在 PETSc 中使用 MATLAB

使用 MATLAB 与 PETSc 有三种基本方式：

1. {any}`sec_matlabdump`：将数据转储到文件，再读入 MATLAB；
2. {any}`sec_matlabsocket`：通过套接字将正在运行的 PETSc 程序连接到 MATLAB 进程，以便在 MATLAB 中交互式输入命令（或运行脚本）；
3. {any}`sec_matlabengine`：通过 MATLAB 引擎在 PETSc 与 MATLAB 之间传递数据。此方式不采用交互式输入，而是由脚本或 PETSc 程序发出 MATLAB 命令。

使用后两种方式时，必须在配置 PETSc 时运行 `./configure`，并指定参数 `--with-matlab [--with-matlab-dir=matlab_root_directory]`。

(sec_matlabdump)=

## 将数据转储供 MATLAB 使用

### 转储 MATLAB 可读的 ASCII 数据

可以将 PETSc 矩阵和向量以 MATLAB 可直接读入的 ASCII 格式输出到屏幕。使用命令行选项 `-vec_view ::ascii_matlab` 或 `-mat_view ::ascii_matlab` 即可。若要写入文件，请使用 `-vec_view :filename.m:ascii_matlab` 或
`-mat_view :filename.m:ascii_matlab`。

使用这些选项后，每次调用 `VecAssemblyEnd()` 或 `MatAssemblyEnd()` 时，PETSc 程序都会打印向量和矩阵。若要更精确地控制转储的时机和对象，可以使用 `VecView()` 和 `MatView()` 函数，并将查看器类型设为
`PETSCVIEWERASCII`（参见 `PetscViewerASCIIOpen()`、`PETSC_VIEWER_STDOUT_WORLD`、
`PETSC_VIEWER_STDOUT_SELF` 或 `PETSC_VIEWER_STDOUT_(MPI_Comm)`）。调用查看器前，先设置输出格式，例如：

```
PetscViewerPushFormat(PETSC_VIEWER_STDOUT_WORLD,PETSC_VIEWER_ASCII_MATLAB);
VecView(A,PETSC_VIEWER_STDOUT_WORLD);
PetscViewerPopFormat(PETSC_VIEWER_STDOUT_WORLD);
```

可以通过以下方式设置输出到 MATLAB 的 PETSc 对象名称：

```
PetscObjectSetName((PetscObject)A,"name");
```

如果未指定名称，PETSc 会通过 `PetscObjectName()` 为对象设置默认名称。

### 将数据转储为 MATLAB 可读取的二进制格式

也可以使用 `$PETSC_DIR/share/petsc/matlab` 中的脚本，将 PETSc 二进制文件（参见 {any}`sec_viewers`）直接读入 MATLAB。这种方式占用的磁盘空间较少；除数据量极小的情况外，均建议采用这种方式。还可以使用

```
PetscViewerPushFormat(viewer,PETSC_VIEWER_BINARY_MATLAB)
```

这样会同时生成 PETSc 二进制文件和对应的 `.info` 文件。在较复杂的情况下（例如使用 `DMDA` 时），`PetscReadBinaryMatlab.m` 会利用 `.info` 文件解析二进制文件。示例参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/tutorials/ex7.c.html">DM Tutorial ex7</a>。
随后可在 MATLAB 中生成便于使用的结构，例如：

```matlab
setenv('PETSC_DIR','~/petsc');
setenv('PETSC_ARCH','arch-darwin-double-debug');
addpath('~/petsc/share/petsc/matlab');
gridData=PetscReadBinaryMatlab('output_file');
```

(sec_matlabsocket)=

## 向交互式 MATLAB 会话发送数据

使用以下函数创建连接到 MATLAB 的查看器：

```
PetscViewerSocketOpen(MPI_Comm,char *machine,int port,PetscViewer *v);
```

（`port` 通常设为 `PETSC_DEFAULT`。如果 MATLAB 交互式会话与 PETSc 程序运行在同一台机器上，`machine` 可设为 `NULL`。）然后通过以下函数发送矩阵或向量：

```
VecView(Vec A,v);
MatView(Mat B,v);
```

有关 PETSc 查看器的更多信息，请参见 {any}`sec_viewers`。可以手动启动 MATLAB，也可以调用 PETSc 函数 `PetscStartMatlab(MPI_Comm,char *machine,char *script,FILE **fp)`；其中 `machine` 和 `script` 均可设为 `NULL`。此外，也可以在 MATLAB 中通过 `launch()` 启动 PETSc 程序。

要在 MATLAB 中接收对象，请确保 MATLAB 路径中包含
`$PETSC_DIR/$PETSC_ARCH/lib/petsc/matlab` 和
`$PETSC_DIR/share/petsc/matlab`。调用 `p = PetscOpenSocket();`；如果调用 `PetscViewerSocketOpen()` 时指定了端口号，则调用 `p = PetscOpenSocket(portnum)`。随后，`a = PetscBinaryRead(p);` 会返回 PETSc 传来的对象。
`PetscBinaryRead()` 可以调用多次；每次调用都应对应 PETSc 端的一次查看操作，且该操作只查看一个向量或矩阵。调用 `close()` 可关闭 MATLAB 端的连接。在 PETSc 端，应调用 `PetscViewerDestroy()` 销毁查看器对象。

有关示例（包括向 PETSc 回传数据），请参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex42.c.html">向量教程 ex42</a>
及其配套的 `.m` 文件。

(sec_matlabengine)=

## 使用 MATLAB 计算引擎

通过以下函数创建 MATLAB 引擎：

```
PetscMatlabEngineCreate(MPI_Comm comm,char *machine,PetscMatlabEngine *e);
```

其中，`machine` 是运行 MATLAB 的机器名称；如果 MATLAB 运行在本机上，可以将其设为 `NULL`。可以通过以下函数向 MATLAB 发送对象：

```
PetscMatlabEnginePut(PetscMatlabEngine e,PetscObject obj);
```

可以通过以下方式获取对象：

```
PetscMatlabEngineGet(PetscMatlabEngine e,PetscObject obj);
```

同样，可以通过以下方式发送数组：

```
PetscMatlabEnginePutArray(PetscMatlabEngine e,int m,int n,PetscScalar *array,char *name);
```

并通过以下方式取回它们：

```
PetscMatlabEngineGetArray(PetscMatlabEngine e,int m,int n,PetscScalar *array,char *name);
```

此模式不支持交互式使用 MATLAB，但可以通过以下方式发送 MATLAB 命令：

```
PetscMatlabEngineEvaluate(PetscMatlabEngine,"format",...);
```

其中，`format` 使用通常的 `printf()` 格式。例如：

```
PetscMatlabEngineEvaluate(PetscMatlabEngine,"x = \%g *y + z;",avalue);
```

可通过以下方式设置传递给 MATLAB 的每个 PETSc 变量的名称：

```
PetscObjectSetName((PetscObject)A,"name");
```

可通过以下方式从 MATLAB 获取文本响应：

```
PetscMatlabEngineGetOutput(PetscMatlabEngine,const char *[]);
```

也可以使用：

```
PetscMatlabEnginePrintOutput(PetscMatlabEngine,FILE*).
```

启动 MATLAB 引擎还可以使用快捷方式
`PETSC_MATLAB_ENGINE_(MPI_Comm)`。

如果运行 PETSc 的集群（或机器）没有 MATLAB 许可证，可以尝试在集群的 `head node` 或集群可访问的其他机器上运行 MATLAB，并使用 `-matlab_engine_host hostname` 选项。

## 在集群上激活 MATLAB 计算引擎

若要在无法访问互联网的头节点上激活 MATLAB，请按以下步骤操作。[^matlabsection-footnote]

首先，使用以下命令通过 SSH 登录头节点：ssh node_name

使用以下命令获取主机 ID：ip addr | grep ether [^matlabsection-footnote2]

输出类似：link/ether xx:xx:xx:xx:xx:xx ABC yy:yy:yy:yy:yy:yy

记下 `xx:xx:xx:xx:xx:xx`。

在可访问互联网的计算机上登录 MathWorks 账户，查看账户可用的许可证，并从列表中选择一个。

:::{figure} /images/manual/mathworks-account.png
:::

然后选择 Install and Activate，再选择 Activate to Retrieve License File。

> :::{figure} /images/manual/mathworks-account-2.png
> :::

填写相关信息，然后单击 Continue。

:::{figure} /images/manual/mathworks-account-3.png
:::

页面会显示下载许可证文件的选项。下载该文件，并将其复制到集群上的主目录。然后，在已通过 SSH 登录的头节点上启动 MATLAB。

:::{figure} /images/manual/mathworks-account-4.png
:::

选择 Activate manually without the internet，然后单击 Next >。浏览并找到许可证文件。

:::{figure} /images/manual/mathworks-account-5.png
:::

MATLAB 已激活，可以开始使用。

```{rubric} 脚注
```

[^matlabsection-footnote]: <https://www.mathworks.com/matlabcentral/answers/259627-how-do-i-activate-matlab-or-other-mathworks-products-without-an-internet-connection>

[^matlabsection-footnote2]: <http://www.mathworks.com/matlabcentral/answers/101892>
