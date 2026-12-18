(doc_windows)=

# 在 Microsoft Windows 上安装 PETSc

::: {admonition} 你确定吗？
:class: yellow

你确定要使用 Microsoft Windows 吗？

在 Microsoft Windows 上开发 HPC 软件比在 Linux 和 macOS 系统上更困难。我们建议仅在必要时才为 PETSc 使用 Microsoft Windows 系统。
:::

在 Microsoft Windows 系统上安装 PETSc 有多种方法。

- {any}`sec_linux_on_windows`
- {any}`sec_cygwin_gnu_on_windows`
- {any}`sec_native_compilers_on_windows`
- {any}`sec_msys2_mingw_compilers_on_windows`

______________________________________________________________________

(sec_linux_on_windows)=

## Microsoft Windows 上的 Linux

- 适用于 Linux 的 Microsoft Windows 子系统 2（[WSL2](https://learn.microsoft.com/windows/wsl/install)）。请务必使用 WSL2 以获得最佳性能。
- 适用于 Microsoft Windows 的 [Docker](https://docs.docker.com/docker-for-windows/)。
- 通过 [VirtualBox](https://www.virtualbox.org/) 或类似工具运行的 Linux 虚拟机。一个示例教程位于 <https://www.psychocats.net/ubuntu/virtualbox>。Google 可以提供更多教程。

______________________________________________________________________

(sec_cygwin_gnu_on_windows)=

## Microsoft Windows 上的 Cygwin/GNU 编译器

Cygwin/GNU 编译器允许构建可在 Microsoft Windows 上运行的独立 PETSc 库和二进制文件，并使用 Cygwin 为 BLAS、LAPACK 和 Open MPI 提供的预构建库。

1. 安装 Cygwin：

   从 <https://www.cygwin.com> 下载并安装 Cygwin，并确保安装以下 Cygwin 组件：

   - python3
   - make
   - gcc-core gcc-g++ gcc-fortran
   - liblapack-devel
   - openmpi libopenmpi-devel libhwloc-devel libevent-devel zlib-devel

2. 要使用 Cygwin 安装的 BLAS、LAPACK 和 Open MPI（位于默认位置）进行构建，请执行（在 `Cygwin64 Terminal` 中）：

   ```console
   $ ./configure
   ```

3. 其他配置或构建选项请遵循 Unix 相关说明。

:::{note}
- 使用 Cygwin/GNU 编译器构建的库**不**兼容，也无法与 Microsoft 或 Intel 编译器链接。
- MS-MPI、Intel MPI 等原生库无法从 Cygwin/GNU 编译器中使用。
- 大多数 {ref}`external packages <doc_externalsoftware>` 很可能可以正常工作，但 `configure` 选项 `--download-mpich` 无法使用。
:::

______________________________________________________________________

(sec_native_compilers_on_windows)=

## 原生 Microsoft/Intel Windows 编译器

Microsoft Windows 不提供 Unix shell 环境，且原生 Microsoft 和 Intel 编译器的行为与 Unix 编译器不同。要使用这些编译器，请安装 Cygwin 以提供 Unix 环境。在 Cygwin 下，直接指定原生编译器名称，例如 `cl`、`icx`、`ifort` 或 `ifx`。在配置期间，PETSc 会将这些名称替换为其捆绑的 `win32fe` [^win32] 包装器。这些包装器允许从 Cygwin `make` 使用原生 Microsoft 和 Intel 工具；用户通常不会直接调用这些包装器。

1. 安装 Cygwin：

   从 <https://www.cygwin.com> 下载并安装 Cygwin，并确保安装以下 Cygwin 组件：

   - python3
   - make

   git 和 CMake 等其他 Cygwin 组件可用于安装 {ref}`external packages <doc_externalsoftware>`。

2. 使用 Intel Classic 编译器时，移除 Cygwin `link.exe`：

   Cygwin `link.exe` 可能与 Intel `icl` 和 `ifort` 编译器冲突。如果使用其中任一编译器，请将其从 `Cygwin64 Terminal` 重命名：

   ```console
   $ mv /usr/bin/link.exe /usr/bin/link-cygwin.exe
   ```

3. 使用可正常工作的编译器设置 `Cygwin64 Terminal`：

   在 Cygwin bash 命令 shell 中设置编译器，使 `cl foo.c`、`icx foo.c` 或 `ifx foo.F90` 等命令可在该 shell 中使用。较旧的 oneAPI 安装可以使用 `ifort foo.F` 代替。例如：

   1. 启动面向 Intel 64 和受支持 Visual Studio 版本的 Intel oneAPI 命令提示符。

   2. 在此命令提示符中运行 `Cygwin64 Terminal`，也就是按如下方式运行 `mintty.exe`：

      ```powershell
      C:\cygwin64\bin\mintty.exe -
      ```

   3. 验证所选编译器在此 `Cygwin64 Terminal` 中可用。

   4. 使用所选编译器运行 `configure`，然后按常规说明使用 `make` 构建库。

### 使用 Microsoft Windows 编译器进行配置的示例

在 Microsoft Windows 上，将 `configure` 与当前的 Intel oneAPI C、C++ 和 Fortran 编译器配合使用（不使用 MPI）。Intel `ifx` 编译器目前要求 PETSc 在 Microsoft Windows 上采用静态构建：

```console
$ ./configure --with-cc=icx --with-cxx=icx --with-fc=ifx --with-shared-libraries=0 --with-mpi=0 --download-fblaslapack
```

提供 Intel Classic `ifort` 编译器的较旧 oneAPI 安装可使用：

```console
$ ./configure --with-cc=cl --with-cxx=cl --with-fc=ifort --with-mpi=0 --download-fblaslapack
```

如果不需要使用 Fortran 或 C++，请使用：

```console
$ ./configure --with-cc=cl --with-fc=0 --with-cxx=0 --download-f2cblaslapack
```

:::{note}
- 可以使用 Microsoft `cl` 代替 Intel `icx`，例如 `--with-cc=cl --with-cxx=cl`。
- 在 Cygwin 下，PETSc 会自动将不带路径的 `cl`、`icx`、`ifort` 和 `ifx` 编译器名称映射到其自带的 `win32fe` [^win32] 包装器。
- Intel oneAPI `ifx` 目前仅可与 `--with-shared-libraries=0` 配合使用。
- 该 `--download-package` 选项可能对某些 {ref}`external packages <doc_externalsoftware>` 有效，但对大多数软件包会失败。
:::

### 使用 MPI、MKL

我们在 Microsoft Windows 上同时支持 MS-MPI（64 位）和 Intel MPI。我们还支持将 Intel MKL 用作 BLAS 和 LAPACK 实现。请参阅仓库中当前的 {download}`Intel MPI, MKL, and ifx configuration example <../../config/examples/arch-mswin-icx.py>` 或旧版的 {download}`ifort configuration example <../../config/examples/arch-mswin-icx-ifort.py>`。

:::{warning}
**避免在 \$PATH 中使用空格**

在指定 `configure` 选项时，最好避免使用空格或类似特殊字符。在 Microsoft Windows 上，这通常会影响 MPI 或 MKL 路径。Microsoft Windows 支持目录的 DOS 短名称，因此建议优先使用这种表示法。Cygwin 的 `cygpath` 工具可以转换路径，例如：

```console
$ cygpath -u "$(cygpath -ms '/cygdrive/c/Program Files/Microsoft MPI')"
```
:::

### 项目文件

我们无法为用户提供 Microsoft Visual Studio 项目文件，因为项目文件特定于任意给定 PETSc 构建所使用的 `configure` 选项、{ref}`external packages <doc_externalsoftware>` 的位置、编译器版本等，因此每次 PETSc 构建的项目文件都可能不同。所以，如果您需要与 PETSc 一起使用的项目文件，请执行以下操作。

1. 使用其中一个示例创建一个空项目文件，例如 `$PETSC_DIR/src/ksp/ksp/tutorials/ex2.c`

2. 尝试从 Cygwin bash shell 使用 `make` 编译该示例，即：

   ```console
   $ cd $PETSC_DIR/src/ksp/ksp/tutorials
   $ make ex2
   ```

3. 如果上述操作成功，请确保 `make` 使用的所有编译器/链接器选项也都以正确的表示法出现在项目文件中。

4. 如果出现错误，请重新执行上述步骤。如果所有选项都指定正确，该示例应能在 Microsoft Visual Studio 中编译。

______________________________________________________________________

(sec_msys2_mingw_compilers_on_windows)=

## Microsoft Windows 上的 MSYS2/MinGW（GNU）编译器

这些编译器允许构建独立的 Microsoft Windows 库和应用程序，并与 Microsoft 和 Intel 编译器兼容。

1. 安装 MSYS2 和 MS-MPI：

   从 <https://www.msys2.org> 下载并安装 MSYS2。如果要使用 MPI，我们建议使用来自 <https://learn.microsoft.com/en-us/message-passing-interface/microsoft-mpi> 的 MS-MPI。

2. 更新 MSYS2 并安装基础软件包：

   首先，启动一个 MSYS2 MinGW。然后，使用 `pacman` 更新安装（可能会要求您退出并重新打开 shell）。

   ```console
   $ pacman -Syu
   ```

   安装以下一些 PETSc 依赖项所需的软件包。

   ```console
   $ pacman -S autoconf automake-wrapper bison bsdcpio make git \
   ${MINGW_PACKAGE_PREFIX}-toolchain patch python flex \
   pkg-config pkgfile tar unzip ${MINGW_PACKAGE_PREFIX}-cmake \
   ${MINGW_PACKAGE_PREFIX}-msmpi ${MINGW_PACKAGE_PREFIX}-openblas
   ```

3. 配置：

   这里有两个难点：1）确保 PETSc configure 选择正确的 Python 安装，因为 MSYS2 MinGW shell 中可能有多个可用安装；2）告诉 PETSc MS-MPI `mpiexec` 的位置。我们建议不要使用共享库，因为这样更容易创建独立的二进制文件。

   ```console
   $ /usr/bin/python ./configure --with-mpiexec='/C/Program\ Files/Microsoft\ MPI/Bin/mpiexec' \
   --with-shared-libraries=0
   ```

:::{note}
`MinGW`（GNU）编译器也可以通过 `Cygwin` 安装/使用（不仅限于 MSYS2）。
:::

### 在 Microsoft Windows 上调试

在 Microsoft Windows 上不支持使用 `-start_in_debugger` 运行 PETSc 程序。调试器需要手动启动。请确保您的环境已正确配置，以便使用适合您编译器的调试器。可以使用 Microsoft Visual Studio 启动调试器：

```console
$ devenv ex1.exe
```

Intel Enhanced Debugger：

```console
$ edb ex1.exe
```

或 GNU Debugger

```console
$ gdb ex1.exe
```

```{rubric} Footnotes
```

[^win32]: [PETSc Win32 开发工具前端](https://bitbucket.org/petsc/win32fe)（`win32fe`）：此工具用作 Microsoft 和 Intel 编译器及相关工具的包装器，以便能够使用 Cygwin `make` 和其他 Unix 工具构建 PETSc 库。有关更多信息，请运行 `${PETSC_DIR}/lib/petsc/bin/win32fe/win32fe --help`
