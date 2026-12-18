(ch_matlab)=

# 将 MATLAB 与 PETSc 一起使用

使用 MATLAB 与 PETSc 有三种基本方式：

1. {any}`sec_matlabdump` 到文件中以供读入
   MATLAB，
2. {any}`sec_matlabsocket` 从
   正在运行的 PETSc 程序到 MATLAB 进程，在其中你可以
   交互式键入 MATLAB 命令（或运行脚本），以及
3. {any}`sec_matlabengine` 将数据回送
   并在 PETSc 与 MATLAB 之间往返，其中 MATLAB 命令的发出
   不是交互式地，而是从脚本或 PETSc 程序发出（这使用
   MATLAB 引擎）。

对于后两种方式，必须 `./configure` PETSc，并提供参数 `--with-matlab [--with-matlab-dir=matlab_root_directory]`。

(sec_matlabdump)=

## 为 MATLAB 转储数据

### 转储 ASCII MATLAB 数据

可以将 PETSc 矩阵和向量以 MATLAB 可直接读入的 ASCII 格式转储到屏幕。这通过命令行选项 `-vec_view ::ascii_matlab` 或 `-mat_view ::ascii_matlab` 完成。要写入文件，请使用 `-vec_view :filename.m:ascii_matlab` 或
`-mat_view :filename.m:ascii_matlab`.

这会使 PETSc 程序在每次调用 `VecAssemblyEnd()` 或 `MatAssemblyEnd()` 时打印向量和矩阵。为了更精细地控制何时转储以及转储哪些向量和矩阵，可以使用 `VecView()` 和 `MatView()` 函数，查看器类型为
`PETSCVIEWERASCII`（参见 `PetscViewerASCIIOpen()`、`PETSC_VIEWER_STDOUT_WORLD`、
`PETSC_VIEWER_STDOUT_SELF` 或 `PETSC_VIEWER_STDOUT_(MPI_Comm)`）。
在调用查看器之前，设置输出类型，例如：

```
PetscViewerPushFormat(PETSC_VIEWER_STDOUT_WORLD,PETSC_VIEWER_ASCII_MATLAB);
VecView(A,PETSC_VIEWER_STDOUT_WORLD);
PetscViewerPopFormat(PETSC_VIEWER_STDOUT_WORLD);
```

为 MATLAB 打印的每个 PETSc 变量的名称可通过以下方式设置：

```
PetscObjectSetName((PetscObject)A,"name");
```

如果未指定名称，则使用以下方式为该对象赋予默认名称：
`PetscObjectName()`.

### 为 MATLAB 转储二进制数据

还可以通过脚本将 PETSc 二进制文件（参见 {any}`sec_viewers`）直接读入 MATLAB，这些脚本位于 `$PETSC_DIR/share/petsc/matlab` 中。这需要较少的磁盘空间，除最小数据规模外均推荐使用。还可以使用

```
PetscViewerPushFormat(viewer,PETSC_VIEWER_BINARY_MATLAB)
```

来同时转储 PETSc 二进制文件和相应的 `.info` 文件，`PetscReadBinaryMatlab.m` 将使用该文件在更复杂的情况下（例如使用 `DMDA`）格式化二进制文件。示例参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/tutorials/ex7.c.html">DM Tutorial ex7</a>.
然后在 MATLAB 中可以生成有用的结构。例如：

```matlab
setenv('PETSC_DIR','~/petsc');
setenv('PETSC_ARCH','arch-darwin-double-debug');
addpath('~/petsc/share/petsc/matlab');
gridData=PetscReadBinaryMatlab('output_file');
```

(sec_matlabsocket)=

## 向交互式 MATLAB 会话发送数据

通过以下方式创建到 MATLAB 的查看器：

```
PetscViewerSocketOpen(MPI_Comm,char *machine,int port,PetscViewer *v);
```

（`port` 通常设置为 `PETSC_DEFAULT`；使用 `NULL` 来指定
机器，如果 MATLAB 交互式会话与 PETSc 程序运行在同一台机器上）然后通过以下方式发送矩阵或向量：

```
VecView(Vec A,v);
MatView(Mat B,v);
```

有关 PETSc 查看器的更多信息，请参见 {any}`sec_viewers`。可以手动启动 MATLAB 程序，或使用 PETSc 命令
`PetscStartMatlab(MPI_Comm,char *machine,char *script,FILE **fp)`;
其中 `machine` 和 `script` 可以是 `NULL`。也可以通过 `launch()` 从 MATLAB 启动 PETSc 程序。

要在 MATLAB 中接收对象，请确保
`$PETSC_DIR/$PETSC_ARCH/lib/petsc/matlab` 和
`$PETSC_DIR/share/petsc/matlab` 位于 MATLAB 路径中。使用
`p = PetscOpenSocket();`（或者 `p = PetscOpenSocket(portnum)`，如果你
在调用 `PetscViewerSocketOpen()` 时提供了端口号），然后 `a = PetscBinaryRead(p);` 返回从 PETSc 传递的对象。
`PetscBinaryRead()` 可以被调用任意次数。每次调用
都应在 PETSc 侧对应查看单个向量或矩阵。`close()` 关闭来自 MATLAB 的连接。在 PETSc 侧，应使用以下方式销毁查看器对象：
`PetscViewerDestroy()`.

有关示例（包括将数据发送回 PETSc），请参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex42.c.html">Vec Tutorial ex42</a>
以及关联的 `.m` 文件。

(sec_matlabengine)=

## 使用 MATLAB 计算引擎

通过以下方式创建对 MATLAB 引擎的访问：

```
PetscMatlabEngineCreate(MPI_Comm comm,char *machine,PetscMatlabEngine *e);
```

其中 `machine` 是承载 MATLAB 的机器名称（`NULL` 可用于 localhost）。可以通过以下方式向 MATLAB 发送对象：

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

在此模式下无法交互式使用 MATLAB，但可以通过以下方式发送 MATLAB 命令：

```
PetscMatlabEngineEvaluate(PetscMatlabEngine,"format",...);
```

其中 `format` 具有通常的 `printf()` 格式。例如：

```
PetscMatlabEngineEvaluate(PetscMatlabEngine,"x = \%g *y + z;",avalue);
```

传递给 MATLAB 的每个 PETSc 变量的名称可通过以下方式设置：

```
PetscObjectSetName((PetscObject)A,"name");
```

文本响应可以通过以下方式从 MATLAB 返回：

```
PetscMatlabEngineGetOutput(PetscMatlabEngine,const char *[]);
```

或

```
PetscMatlabEnginePrintOutput(PetscMatlabEngine,FILE*).
```

有一个启动 MATLAB 引擎的快捷方式，使用
`PETSC_MATLAB_ENGINE_(MPI_Comm)`.

如果你在未获得 MATLAB 许可证的集群（或机器）上运行 PETSc，则或许能够在以下位置运行 MATLAB：
集群的 `head node`，或使用 `-matlab_engine_host hostname` 选项的集群可访问的其他机器。

## 在集群上许可 MATLAB 计算引擎

在无法访问互联网的头节点上激活 MATLAB。[^matlabsection-footnote]

首先使用以下命令 ssh 进入头节点：ssh node_name

使用以下命令获取主机 ID：ip addr | grep ether [^matlabsection-footnote2] 你将看到类似以下内容：link/ether xx:xx:xx:xx:xx:xx ABC yy:yy:yy:yy:yy:yy 记下该值：xx:xx:xx:xx:xx:xx

从可访问互联网的计算机登录你的 MathWorks 账户。你将看到你的账户可用的许可证。从列表中选择一个许可证。

:::{figure} /images/manual/mathworks-account.png
:::

然后，选择 Install and Activate 选项，并选择 Activate to Retrieve License File 选项。

> :::{figure} /images/manual/mathworks-account-2.png
> :::

输入信息并单击 Continue。

:::{figure} /images/manual/mathworks-account-3.png
:::

将出现下载 License 文件的选项。下载它并将许可证文件复制到集群（你的主目录）。现在，在已 ssh 进入的头节点上启动 MATLAB。

:::{figure} /images/manual/mathworks-account-4.png
:::

选择 Activate manually without the internet 选项并单击 Next >。浏览并定位许可证文件。

:::{figure} /images/manual/mathworks-account-5.png
:::

MATLAB 已激活并可供使用。

```{rubric} 脚注
```

[^matlabsection-footnote]: <https://www.mathworks.com/matlabcentral/answers/259627-how-do-i-activate-matlab-or-other-mathworks-products-without-an-internet-connection>

[^matlabsection-footnote2]: <http://www.mathworks.com/matlabcentral/answers/101892>
