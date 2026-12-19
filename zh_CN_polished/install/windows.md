(doc_windows)=

# 在 Microsoft Windows 上安装 PETSc

::: {admonition} 确定要这样做吗？
:class: yellow

确定要使用 Microsoft Windows 吗？

在 Microsoft Windows 上开发 HPC 软件比在 Linux 和 macOS 上更困难。我们建议仅在必要时才在 Microsoft Windows 系统上使用 PETSc。
:::

在 Microsoft Windows 系统上安装 PETSc 有多种方式。

- {any}`sec_linux_on_windows`
- {any}`sec_cygwin_gnu_on_windows`
- {any}`sec_native_compilers_on_windows`
- {any}`sec_msys2_mingw_compilers_on_windows`

______________________________________________________________________

(sec_linux_on_windows)=

## 在 Microsoft Windows 上运行 Linux

- Microsoft Windows 子系统 Linux 版 2（[WSL2](https://learn.microsoft.com/windows/wsl/install)）。为获得最佳性能，请务必使用 WSL2。
- 适用于 Microsoft Windows 的 [Docker](https://docs.docker.com/docker-for-windows/)。
- 通过 [VirtualBox](https://www.virtualbox.org/) 或类似工具运行 Linux 虚拟机。示例教程见 <https://www.psychocats.net/ubuntu/virtualbox>，也可以通过 Google 搜索其他教程。

______________________________________________________________________

(sec_cygwin_gnu_on_windows)=

## Microsoft Windows 上的 Cygwin/GNU 编译器

Cygwin/GNU 编译器可用于构建能在 Microsoft Windows 上运行的独立 PETSc 库和二进制文件，并可使用 Cygwin 提供的 BLAS、LAPACK 和 Open MPI 预编译库。

1. 安装 Cygwin：

   从 <https://www.cygwin.com> 下载并安装 Cygwin，并确保安装以下 Cygwin 组件：

   - python3
   - make
   - gcc-core gcc-g++ gcc-fortran
   - liblapack-devel
   - openmpi libopenmpi-devel libhwloc-devel libevent-devel zlib-devel

2. 若要使用默认安装位置的 Cygwin BLAS、LAPACK 和 Open MPI 进行构建，请在 `Cygwin64 Terminal` 中执行：

   ```console
   $ ./configure
   ```

3. 如需进行其他配置或指定构建选项，请参阅 Unix 相关说明。

:::{note}
- 使用 Cygwin/GNU 编译器构建的库与 Microsoft 或 Intel 编译器不兼容，不能与这些编译器生成的代码链接。
- 使用 Cygwin/GNU 编译器构建的程序不能使用 MS-MPI、Intel MPI 等原生库。
- 大多数 {ref}`外部软件包 <doc_externalsoftware>` 应该都能正常使用，但 `configure` 选项 `--download-mpich` 除外。
:::

______________________________________________________________________

(sec_native_compilers_on_windows)=

## 原生 Microsoft/Intel Windows 编译器

Microsoft Windows 不提供 Unix shell 环境，而且 Microsoft 和 Intel 的原生编译器与 Unix 编译器的行为不同。要使用这些编译器，请安装 Cygwin，以提供 Unix 环境。在 Cygwin 中直接指定原生编译器名称，例如 `cl`、`icx`、`ifort` 或 `ifx`。配置时，PETSc 会将这些名称替换为其自带的 `win32fe` [^win32] 包装器。借助这些包装器，可以在 Cygwin 的 `make` 中使用 Microsoft 和 Intel 原生工具；通常无需直接调用包装器。

1. 安装 Cygwin：

   从 <https://www.cygwin.com> 下载并安装 Cygwin，并确保安装以下组件：

   - python3
   - make

   安装 {ref}`外部软件包 <doc_externalsoftware>` 时，git 和 CMake 等其他 Cygwin 组件也会派上用场。

2. 使用 Intel Classic 编译器时，移除 Cygwin 的 `link.exe`：

   Cygwin 的 `link.exe` 可能与 Intel `icl` 和 `ifort` 编译器冲突。如果使用其中任一编译器，请在 `Cygwin64 Terminal` 中将其重命名：

   ```console
   $ mv /usr/bin/link.exe /usr/bin/link-cygwin.exe
   ```

3. 在 `Cygwin64 Terminal` 中配置可用的编译器：

   在 Cygwin bash 命令行 shell 中配置编译器，确保可以在该 shell 中运行 `cl foo.c`、`icx foo.c` 或 `ifx foo.F90` 等命令。较旧的 oneAPI 安装也可以使用 `ifort foo.F`。例如：

   1. 启动适用于 Intel 64 和受支持 Visual Studio 版本的 Intel oneAPI 命令提示符。

   2. 在此命令提示符中运行 `Cygwin64 Terminal`，即按如下方式启动 `mintty.exe`：

      ```powershell
      C:\cygwin64\bin\mintty.exe -
      ```

   3. 验证所选编译器可在此 `Cygwin64 Terminal` 中使用。

   4. 使用所选编译器运行 `configure`，然后按照常规说明运行 `make` 构建库。

### 使用 Microsoft Windows 编译器进行配置的示例

在 Microsoft Windows 上，使用当前的 Intel oneAPI C、C++ 和 Fortran 编译器运行 `configure`（不使用 MPI）。Intel `ifx` 编译器目前要求在 Microsoft Windows 上静态构建 PETSc：

```console
$ ./configure --with-cc=icx --with-cxx=icx --with-fc=ifx --with-shared-libraries=0 --with-mpi=0 --download-fblaslapack
```

较早版本的 oneAPI（提供 Intel Classic `ifort` 编译器）可使用：

```console
$ ./configure --with-cc=cl --with-cxx=cl --with-fc=ifort --with-mpi=0 --download-fblaslapack
```

如果不需要使用 Fortran 或 C++，可使用：

```console
$ ./configure --with-cc=cl --with-fc=0 --with-cxx=0 --download-f2cblaslapack
```

:::{note}
- 可以使用 Microsoft `cl` 代替 Intel `icx`，例如 `--with-cc=cl --with-cxx=cl`。
- 在 Cygwin 下，PETSc 会自动将不带路径的 `cl`、`icx`、`ifort` 和 `ifx` 编译器名称映射到其自带的 `win32fe` [^win32] 包装器。
- Intel oneAPI `ifx` 目前仅支持 `--with-shared-libraries=0`。
- `--download-package` 选项可能适用于某些 {ref}`外部软件包 <doc_externalsoftware>`，但对大多数软件包会失败。
:::

### 使用 MPI 和 MKL

我们支持在 Microsoft Windows 上使用 MS-MPI（64 位）和 Intel MPI，也支持使用 Intel MKL 实现 BLAS 和 LAPACK。请参阅仓库中的 {download}`Intel MPI、MKL 和 ifx 配置示例 <../../config/examples/arch-mswin-icx.py>`，或旧版的 {download}`ifort 配置示例 <../../config/examples/arch-mswin-icx-ifort.py>`。

:::{warning}
**避免在 \$PATH 中使用空格**

指定 `configure` 选项时，最好避免使用空格或类似的特殊字符。在 Microsoft Windows 上，这通常涉及 MPI 或 MKL 的路径。Microsoft Windows 支持目录的 DOS 短名称，因此建议使用短名称。Cygwin 的 `cygpath` 工具可以转换路径，例如：

```console
$ cygpath -u "$(cygpath -ms '/cygdrive/c/Program Files/Microsoft MPI')"
```
:::

### 项目文件

我们无法为用户提供 Microsoft Visual Studio 项目文件，因为这类文件取决于具体 PETSc 构建所用的 `configure` 选项、{ref}`外部软件包 <doc_externalsoftware>` 的位置、编译器版本等。因此，不同的 PETSc 构建可能需要不同的项目文件。如果您需要使用 PETSc 的项目文件，请按以下步骤操作。

1. 选取一个示例，并为其创建空项目文件，例如 `$PETSC_DIR/src/ksp/ksp/tutorials/ex2.c`

2. 在 Cygwin bash shell 中使用 `make` 尝试编译该示例：

   ```console
   $ cd $PETSC_DIR/src/ksp/ksp/tutorials
   $ make ex2
   ```

3. 如果编译成功，请确保项目文件中包含 `make` 使用的所有编译器和链接器选项，并采用正确的表示法。

4. 如果出现错误，请重复上述步骤。如果所有选项都已正确指定，该示例就应能在 Microsoft Visual Studio 中编译。

______________________________________________________________________

(sec_msys2_mingw_compilers_on_windows)=

## Microsoft Windows 上的 MSYS2/MinGW（GNU）编译器

使用这些编译器可以构建独立的 Microsoft Windows 库和应用程序，并使其与 Microsoft 和 Intel 编译器兼容。

1. 安装 MSYS2 和 MS-MPI：

   从 <https://www.msys2.org> 下载并安装 MSYS2。若要使用 MPI，建议安装 <https://learn.microsoft.com/en-us/message-passing-interface/microsoft-mpi> 提供的 MS-MPI。

2. 更新 MSYS2 并安装基础软件包：

   首先启动 MSYS2 MinGW shell，然后使用 `pacman` 更新 MSYS2（系统可能会提示您退出并重新打开 shell）。

   ```console
   $ pacman -Syu
   ```

   安装以下软件包；PETSc 的部分依赖项需要这些软件包。

   ```console
   $ pacman -S autoconf automake-wrapper bison bsdcpio make git \
   ${MINGW_PACKAGE_PREFIX}-toolchain patch python flex \
   pkg-config pkgfile tar unzip ${MINGW_PACKAGE_PREFIX}-cmake \
   ${MINGW_PACKAGE_PREFIX}-msmpi ${MINGW_PACKAGE_PREFIX}-openblas
   ```

3. 配置：

   这里有两个需要注意的问题：一是确保 PETSc 的配置过程使用正确的 Python 安装，因为 MSYS2 MinGW shell 中可能有多个 Python 安装；二是指定 MS-MPI `mpiexec` 的位置。我们建议禁用共享库，这样更容易生成独立的可执行文件。

   ```console
   $ /usr/bin/python ./configure --with-mpiexec='/C/Program\ Files/Microsoft\ MPI/Bin/mpiexec' \
   --with-shared-libraries=0
   ```

:::{note}
`MinGW`（GNU）编译器也可以通过 `Cygwin` 安装和使用，不仅限于 MSYS2。
:::

### 在 Microsoft Windows 上调试

在 Microsoft Windows 上，不支持使用 `-start_in_debugger` 运行 PETSc 程序；需要手动启动调试器。请确保环境已正确配置，以便使用与所用编译器相对应的调试器。可通过以下命令启动 Microsoft Visual Studio：

```console
$ devenv ex1.exe
```

Intel 增强型调试器：

```console
$ edb ex1.exe
```

或 GNU 调试器

```console
$ gdb ex1.exe
```

```{rubric} Footnotes
```

[^win32]: [PETSc Win32 开发工具前端](https://bitbucket.org/petsc/win32fe)（`win32fe`）：此工具用于封装 Microsoft 和 Intel 编译器及相关工具，以便使用 Cygwin `make` 和其他 Unix 工具构建 PETSc 库。更多信息请运行 `${PETSC_DIR}/lib/petsc/bin/win32fe/win32fe --help`