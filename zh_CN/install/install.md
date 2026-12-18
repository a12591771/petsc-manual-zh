(doc_config_faq)=

# 配置 PETSc

:::{important}
通过代码仓库获取 PETSc，或下载最新的 tar 包：{ref}`download documentation <doc_download>`。

有关安装过程的逐步讲解，请参见 {ref}`quick-start tutorial <tut_install>`。
:::

```{contents} Table of Contents
:backlinks: entry
:depth: 1
:local: true
```

## 常见用法示例

:::{attention}
`config/examples/*.py` 中有许多示例 `configure` 脚本。这些脚本涵盖了各种各样的系统，我们也会在本地使用其中一些脚本进行测试。您可以修改并运行这些文件，而不必自己编写脚本。例如，运行仓库中的 {download}`macOS debug configuration <../../config/examples/arch-ci-macos-dbg.py>`：

```console
$ ./config/examples/arch-ci-macos-dbg.py
```

如果我们还没有针对某个系统的此类 `configure` 脚本，和/或 examples 目录中的脚本已过时，欢迎您通过将建议提交至 <mailto:petsc-maint@mcs.anl.gov> 来提供反馈。更多信息请参见错误报告 {ref}`documentation <doc_creepycrawly>`。
:::

- 如果您本地没有 Fortran 编译器或 [MPICH](https://www.mpich.org/)（并且只想从 C 使用 PETSc）。

  ```console
  $ ./configure --with-cc=gcc --with-cxx=0 --with-fc=0 --download-f2cblaslapack --download-mpich
  ```

- 与上述相同——但安装到用户指定的（prefix）位置。

  ```console
  $ ./configure --prefix=/path/to/petsc-install --with-cc=gcc --with-cxx=0 --with-fc=0 --download-f2cblaslapack --download-mpich
  ```

- 如果 [BLAS/LAPACK]、MPI 源码（在大多数 Linux 发行版中位于 "-devel" 包中）已安装在默认的系统/编译器位置，并且 `mpicc`、`mpif90`、mpiexec 可通过 `$PATH` 使用——那么 configure 不需要任何额外选项。

  ```console
  $ ./configure
  ```

- 如果 [BLAS/LAPACK]、MPI 已安装在已知的用户位置，请使用：

  ```console
  $ ./configure --with-blaslapack-dir=/usr/local/blaslapack --with-mpi-dir=/usr/local/mpich
  ```

  或

  ```console
  $ ./configure --with-blaslapack-dir=/usr/local/blaslapack --with-cc=/usr/local/mpich/bin/mpicc --with-fc=/usr/local/mpich/bin/mpif90 --with-mpiexec=/usr/local/mpich/bin/mpiexec
  ```

::: {admonition} 注意
:class: yellow

configure 选项 `CFLAGS`、`CXXFLAGS` 和 `FFLAGS` 会覆盖 PETSc 默认使用的大部分标志。这通常不可取。若要改为追加到默认标志，请使用 `COPTFLAGS`、`CXXOPTFLAGS` 和 `FOPTFLAGS`（它们适用于 ./configure 的所有用法）。`CUDAFLAGS`、`HIPFLAGS` 和 `SYCLFLAGS` 也是如此。
:::

::: {admonition} 注意
:class: yellow

在上述情况下，不要指定 `--with-cc`、`--with-fc` 等（当使用 `--with-mpi-dir` 时）——这样 `mpicc`/ `mpif90` 将从 mpi-dir 中获取！
:::

- 构建 PETSc 的 Complex 版本（使用 c++ 编译器）：

  ```console
  $ ./configure --with-cc=gcc --with-fc=gfortran --with-cxx=g++ --with-clanguage=cxx --download-fblaslapack --download-mpich --with-scalar-type=complex
  ```

- 安装两种 PETSc 变体，一种使用 gnu，另一种使用 Intel 编译器。为每次构建指定不同的 `$PETSC_ARCH`。更多建议请参见多套 PETSc 安装 {ref}`documentation <doc_multi>`：

  ```console
  $ ./configure PETSC_ARCH=linux-gnu --with-cc=gcc --with-cxx=g++ --with-fc=gfortran --download-mpich
  $ make PETSC_ARCH=linux-gnu all test
  $ ./configure PETSC_ARCH=linux-oneapi --with-cc=icx --with-cxx=icpx --with-fc=ifx --download-mpich --with-blaslapack-dir=/usr/local/mkl
  $ make PETSC_ARCH=linux-oneapi all test
  ```

(doc_config_compilers)=

## 编译器

:::{important}
如果未指定编译器，configure 将按以下顺序自动在用户的 `$PATH` 中查找可用的 MPI 编译器或常规编译器：

1. `mpicc`/`mpicxx`/`mpif90`
2. `gcc`/`g++`/`gfortran`
3. `cc`/`CC` 等。
:::

- 分别使用选项 `--with-cc`/`--with-cxx`/`--with-fc` 指定 C、C++ 和 Fortran 编译器：

  ```console
  $ ./configure --with-cc=gcc --with-cxx=g++ --with-fc=gfortran
  ```

:::{important}
最好使用 MPI 编译器包装器 [^id9]。可以通过指定 `--with-cc=mpicc` 或 `--with-mpi-dir`（而不要指定 `--with-cc=gcc`）来实现。

```console
$ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
```

或者采用以下方式（但**不要** `--with-cc=gcc`）

```console
$ ./configure --with-mpi-dir=/path/to/mpich
```

有关如何选择特定的 MPI 编译器包装器或 MPI 编译器包装器所使用的具体编译器，请参见 {any}`doc_config_mpi`。
:::

- 如果 Fortran 编译器不可用或不需要，请使用以下方式禁用：

  ```console
  $ ./configure --with-fc=0
  ```

- 如果 c++ 编译器不可用或不需要，请使用以下方式禁用：

  ```console
  $ ./configure --with-cxx=0
  ```

`configure` 默认以调试模式构建 PETSc。可以使用 `configure` 选项 `--with-debugging=0` 切换到优化模式（我们建议为调试构建和优化构建使用不同的 `$PETSC_ARCH`，例如 arch-debug 和 arch-opt；这样只需更改 `$PETSC_ARCH` 的值，即可在调试代码与性能运行之间切换）。更多详情请参见多套安装 {ref}`documentation <doc_multi>`。

此外，还可以使用选项 `COPTFLAGS`、`FOPTFLAGS`、`CXXOPTFLAGS` 指定更合适的优化标志。例如，在使用 gnu 编译器及相应优化标志时：

```console
$ ./configure --with-cc=gcc --with-cxx=g++ --with-fc=gfortran --with-debugging=0 COPTFLAGS='-O3 -march=native -mtune=native' CXXOPTFLAGS='-O3 -march=native -mtune=native' FOPTFLAGS='-O3 -march=native -mtune=native' --download-mpich
```

:::{warning}
对于某些编译器，`configure` 无法检测编译器库。此时可以使用 `LIBS` 选项指定额外的系统/编译器库：

```console
$ ./configure --LIBS='-ldl /usr/lib/libm.a'
```
:::

(doc_config_externalpack)=

## 外部包

::: {admonition} 注意
:class: yellow

[BLAS/LAPACK] 是唯一**必需**的 {ref}`external package <doc_externalsoftware>`
（当然，编译器和 `make` 等构建工具除外）。如果仅进行串行处理，PETSc 可以在没有 MPI 支持的情况下构建和运行。

对于与 PETSc 一起使用的任何 {ref}`external packages <doc_externalsoftware>`，我们强烈建议让 PETSc 下载并安装这些包，而不是先自行单独安装。这样可以确保：

- 这些包会使用与 PETSc 相同的编译器和编译器选项安装，以便它们能够协同工作。
- 会安装该包的**兼容**版本。该包的通用安装可能与 PETSc 不兼容（原因可能是版本差异，也可能是需要额外补丁才能与 PETSc 一起工作）。
- 某些软件包包含尚未纳入上游发布的错误修复、可移植性补丁以及依赖包升级，因此可能与 PETSc 兼容性不佳。
:::

PETSc 为各种 {ref}`external packages <doc_externalsoftware>` 提供接口。在 PETSc 应用程序中，可以选择使用 [HYPRE]、[MUMPS] 等外部求解器。

PETSc `configure` 能够下载并安装这些 {ref}`external packages <doc_externalsoftware>`。或者，如果这些软件包已经安装，则 `configure` 可以检测并使用它们。

如果你位于防火墙之后且无法使用代理进行下载，或者网络非常慢，请使用附加选项 `--with-packages-download-dir=/path/to/dir`。这会触发 `configure` 打印你必须下载的所有软件包的 URL。然后，你可以将软件包下载到某个目录（不要解压或解开这些文件），再将 `configure` 指向这些软件包副本，而不是尝试直接从互联网下载它们。

以下模式可用于下载/安装 {ref}`external packages <doc_externalsoftware>`（使用 `configure`）。

- `--download-PACKAGENAME`：下载指定软件包并安装，使 PETSc 能够使用该软件包。**这是将任何外部软件包与 PETSc 结合使用的推荐方法**：

  ```console
  $ ./configure --download-fblaslapack --download-mpich
  ```

- `--download-PACKAGENAME=/path/to/PACKAGENAME.tar.gz`：如果 `configure` 无法自动下载该软件包（由于网络/防火墙问题），可以通过其他方式下载该软件包（例如通过另一台机器使用 wget、curl 或 scp）。下载 tar 文件后，可通过此选项将该文件的路径指定给 configure。`configure` 将接着安装该软件包，然后用它配置 PETSc：

  ```console
  $ ./configure --download-mpich=/path/to/mpich.tar.gz
  ```

- `--with-PACKAGENAME-dir=/path/to/dir`：如果外部软件包已经安装，请向 `configure` 指定其位置（它将尝试从该位置检测并包含相关库文件）。通常，这对应于该软件包的顶层安装目录：

  ```console
  $ ./configure --with-mpi-dir=/path/to/mpich
  ```

- `--with-PACKAGENAME-include=/path/to/include/dir` 和 `--with-PACKAGENAME-lib=LIBRARYLIST`：通常，一个软件包完全由它的 include 文件位置和库列表定义。如果该软件包已经安装，可以使用这两个选项向 `configure` 指定该软件包。例如：

  ```console
  $ ./configure --with-superlu-include=/path/to/superlu/include --with-superlu-lib=/path/to/superlu/lib/libsuperlu.a
  ```

  或

  ```console
  $ ./configure --with-parmetis-include=/path/to/parmetis/include --with-parmetis-lib="-L/path/to/parmetis/lib -lparmetis -lmetis"
  ```

  或

  ```console
  $ ./configure --with-parmetis-include=/path/to/parmetis/include --with-parmetis-lib="[/path/to/parmetis/lib/libparmetis.a,/path/to/parmetis/lib/libmetis.a]"
  ```

:::{note}
- 运行 `./configure --help` 以获取 {ref}`external packages <doc_externalsoftware>` 列表及相应的附加选项（例如，对于 [MPICH]，使用 `--with-mpiexec`）。
- 通常对于任何给定软件包，会使用上述安装模式之一，而不混合使用。（即应避免组合`--with-mpi-dir`和`--with-mpi-include`等。）
- 某些软件包可能不支持`--download-PACKAGENAME`或`--with-PACKAGENAME-dir`等特定选项。像Microsoft Windows这样的架构可能在这些选项上存在问题。在这些情况下，应优先使用`--with-PACKAGENAME-include`和`--with-PACKAGENAME-lib`选项。
:::

- `--with-packages-build-dir=PATH`：默认情况下，外部软件包将被解压，构建过程在`$PETSC_DIR/$PETSC_ARCH/externalpackages`中运行。不过可以选择不同的位置来解压这些软件包并运行构建过程。

(doc_config_blaslapack)=

## BLAS/LAPACK

这些软件包提供PETSc使用的一些基本数值内核。`configure`会自动在某些标准位置查找[BLAS/LAPACK]，在大多数系统上，您无需在`configure`命令中提供关于[BLAS/LAPACK]的任何信息。

可以使用以下选项让`configure`自动下载/安装[BLAS/LAPACK]：

- 当存在Fortran编译器时：

  ```console
  $ ./configure --download-fblaslapack
  ```

- 或者在未使用Fortran编译器配置时——即`--with-fc=0`：

  ```console
  $ ./configure --download-f2cblaslapack
  ```

或者，可以使用其他选项，例如以下之一：

```console
$ ./configure --with-blaslapack-lib=libsunperf.a
$ ./configure --with-blas-lib=libblas.a --with-lapack-lib=liblapack.a
$ ./configure --with-blaslapack-dir=/soft/com/packages/intel/13/079/mkl
```

### Intel MKL

Intel通过[MKL]库提供[BLAS/LAPACK]。可以将它指定给PETSc `configure`，使用`--with-blaslapack-dir=$MKLROOT`或`--with-blaslapack-dir=/soft/com/packages/intel/13/079/mkl`。如果上述选项不起作用，可以使用Intel [MKL Link Line Advisor]确定适用于你的编译器的正确库列表，并通过`configure`选项`--with-blaslapack-lib`进行指定。在非Intel CPU上使用Intel MKL时，有一种变通方法可以强制MKL选择优化的代码路径。详情请参见{ref}`the manual <ch_blas_lapack_mkl_on_amd>`。

### IBM ESSL

遗憾的是，IBM 的 [ESSL] 并不包含某些软件包（如 [SuperLU]）所期望的全部 [BLAS/LAPACK] 例程；尤其是 slamch、dlamch 和 xerbla。在这种情况下，我们不建议使用 [ESSL]，而建议使用 `--download-fblaslapack`。如果确实想使用 [ESSL]，请参见 <https://www.pdc.kth.se/hpc-services>。

(doc_config_mpi)=

## MPI

消息传递接口（MPI）为 PETSc 提供并行功能。

MPI 可能已经安装。IBM、Intel、NVIDIA 和 Cray 提供各自的实现，Linux 和 macOS 的包管理器也提供名为 MPICH 和 Open MPI 的开源版本。如果尚未安装 MPI，可使用以下选项让 PETSc 的 `configure` 下载并安装 MPI。

- 对于 [MPICH]：

  ```console
  $ ./configure --download-mpich
  ```
  如果还指定了 `--with-cuda` 或 `--with-hip`，MPICH 将自动构建为 GPU 感知版本。


- 对于 [Open MPI]：

  ```console
  $ ./configure --download-openmpi
  ```
  如果还指定了 `--with-cuda`，则 Open MPI 将自动构建为 CUDA 感知版本。但是，要构建 ROCm 感知的 Open MPI，需指定 `--with-hip` 和 `--download-ucx`（或通过 `--with-ucx-dir=<DIR>` 指定一个预构建的、启用 ROCm 的 ucx）。


- 不使用 MPI：

  ```console
  $ ./configure --with-mpi=0
  ```

- 使用已安装的 MPI 版本

  ```console
  $ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
  ```

- Intel MPI 库提供带有编译器特定名称的 MPI 编译器包装器。

  GNU 编译器：`gcc`、`g++`、`gfortran`：

  ```console
  $ ./configure --with-cc=mpigcc --with-cxx=mpigxx --with-fc=mpif90
  ```

  “旧版”Intel 编译器：`icc`、`icpc` 和 `ifort`：

  ```console
  $ ./configure --with-cc=mpiicc --with-cxx=mpiicpc --with-fc=mpiifort
  ```

  它们可能无法与某些 Intel MPI 库版本配合使用。在这些情况下，请使用

  ```console
  $ export I_MPI_CC=icc && export I_MPI_CXX=icpc && export I_MPI_F90=ifort
  $ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
  ```

- “新版”oneAPI Intel 编译器：`icx`、`icpx` 和 `ifx`：

  ```console
  $ ./configure --with-cc=mpiicx --with-cxx=mpiicpx --with-fc=mpiifx
  ```

  它们可能无法与某些 Intel MPI 库版本配合使用。在这些情况下，请使用

  ```console
  $ export I_MPI_CC=icx && export I_MPI_CXX=icpx && export I_MPI_F90=ifx
  $ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
  ```

- 在 Cray 系统上，加载相应的 MPI 模块后，常规编译器 `cc`、`CC` 和 `ftn` 会自动变为 MPI 编译器包装器。

  ```console
  $ ./configure --with-cc=cc --with-cxx=CC --with-fc=ftn
  ```

- 可以不提供 MPI 编译器包装器，而是提供 MPI 安装目录，MPI 编译器包装器位于该目录的 bin 目录中，
  （无需另外指定 `--with-cc` 等）使用

  ```console
  $  ./configure --with-mpi-dir=/absolute/path/to/mpi/install/directory
  ```

- 要控制由 `mpicc`、`mpicxx` 和 `mpif90` 选择的编译器，可以使用适用于相应 MPI 库的环境变量。对于 Intel MPI、MPICH 和 Open MPI，这些变量为

  ```console
  $ export I_MPI_CC=c_compiler && export I_MPI_CXX=c++_compiler && export I_MPI_F90=fortran_compiler
  $ export MPICH_CC=c_compiler && export MPICH_CXX=c++_compiler && export MPICH_FC=fortran_compiler
  $ export OMPI_CC=c_compiler && export OMPI_CXX=c++_compiler && export OMPI_FC=fortran_compiler
  ```

  然后，使用

  ```console
  $ ./configure --with-cc=mpicc --with-fc=mpif90 --with-cxx=mpicxx
  ```

  除非绝对必要，否则我们建议避免使用这些环境变量。它们很容易被忘记，或者可能被设置后又被遗忘，从而导致意外行为。

  还应避免使用 `--with-cc="mpicc -cc=icx"` 语法——这可能破坏某些构建（例如使用 CMake 的外部软件包）。

  :::{note}
  Intel 环境变量 `I_MPI_CC`、`I_MPI_CXX` 和 `I_MPI_F90` 还会改变编译器特定的 MPI 编译器包装器 `mpigcc`、`mpigxx`、`mpif90`、`mpiicx`、`mpiicpx`、`mpiifx`、`mpiicc`、`mpiicpc` 和 `mpiifort` 的行为。这些变量可能会被某些模块自动设置。因此必须小心，确保使用的是所需的编译器。
  :::

### 使用 Open MPI 共享库进行安装

[Open MPI] 默认使用共享库。其编译器包装器通常会为链接的可执行文件添加 runpath 或 rpath，因此当该路径能够定位已安装的 Open MPI 库时，无需额外设置库路径。

如果 Open MPI 安装在非标准位置，并且无法通过系统搜索路径或可执行文件的运行路径找到其库，请在运行 PETSc `configure` 之前将库目录添加到 `$LD_LIBRARY_PATH`。 [Open MPI] [安装说明]介绍了哪些情况下需要这样做。运行时库搜索路径设置不正确时，可能会出现如下消息：

```text
UNABLE to EXECUTE BINARIES for config/configure.py
-------------------------------------------------------------------------------
Cannot run executables created with C. If this machine uses a batch system
to submit jobs you will need to configure using/configure.py with the additional option --with-batch.
Otherwise there is problem with the compilers. Can you compile and run code with your C/C++ (and maybe Fortran) compilers?
```

或者运行使用 [Open MPI] 编译的代码时：

```text
error while loading shared libraries: libmpi.so.0: cannot open shared object file: No such file or directory
```

(doc_macos_install)=

## 在 macOS 上安装

在 macOS 上进行开发时，我们建议**同时**安装 Apple Xcode GUI 开发系统（从 Apple macOS 商店安装）和 Xcode 命令行工具 [^id10]，安装命令为

```console
$ xcode-select --install
```

Apple 编译器是 `clang` 和 `clang++` [^id11]。Apple 还提供 `/usr/bin/gcc`，但令人困惑的是，它是指向 `clang` 编译器的链接，而不是 GNU 编译器。

我们还建议安装包管理器 [homebrew](https://brew.sh/)。要安装 `gfortran`，可以使用

```console
$ brew update
$ brew list            # Show all packages installed through brew
$ brew upgrade         # Update packages already installed through brew
$ brew install gcc
```

这会安装 `gfortran`、`gcc` 和 `g++`。Homebrew 还提供带版本后缀的编译器名称，例如 `gfortran-MAJOR`、`gcc-MAJOR` 和 `g++-MAJOR`。

升级 macOS 后，通常需要使用 Apple 标准软件更新系统来更新 Xcode 图形界面开发系统或 Xcode 命令行工具。

最好在所有 macOS 或 Xcode 升级后更新 `brew`（使用 `brew upgrade`）。有时 `gfortran` 或其依赖项在升级后无法正常工作。要重建 Homebrew 安装，请将已安装的软件包保存到 `Brewfile` 中，然后移除并重新安装它们：

```console
$ brew bundle dump --force        # Write ./Brewfile listing formulae and casks
$ brew uninstall --force $(brew list)
$ brew cleanup
$ brew update
$ brew bundle install             # Reinstall everything from the Brewfile
```

参见 [Homebrew Bundle 文档](https://docs.brew.sh/Brew-Bundle-and-Brewfile)。

(doc_config_install)=

## 安装位置：原地安装或异地安装

默认情况下，PETSc 执行原地安装，即库保留在用于编译 PETSc 的同一目录中。这对于跟踪 PETSc git 仓库 main 或 release 分支的应用程序开发者特别有用，因为更新后的重新构建非常快速且轻松。

:::{note}
库和包含文件位于 `$PETSC_DIR/$PETSC_ARCH/lib` 和 `$PETSC_DIR/$PETSC_ARCH/include`
:::

### 使用 `--prefix` 进行异地安装

要将库和包含文件安装到另一个位置，请使用 `--prefix` 选项

```console
$ ./configure --prefix=/path/to/petsc-install --some-other-options
```

库和包含文件将位于 `/path/to/petsc-install/lib` 和 `/path/to/petsc-install/include`。

### 安装到根位置，**不推荐**（不常见）

:::{warning}
绝不应使用 root 权限对任何软件包运行 `configure` 或 make。**这样做风险自负**。
:::

如果希望将 PETSc 安装到需要 root 权限的常见系统位置（如 `/usr/local` 或 `/opt`），我们建议使用用户权限为 PETSc 创建一个目录，然后以**普通/非 root**用户身份执行 PETSc 安装：

```console
$ sudo mkdir /opt/petsc
$ sudo chown user:group /opt/petsc
$ cd "$PETSC_DIR"
$ ./configure --prefix=/opt/petsc/my-root-petsc-install --some-other-options
$ make
$ make install
```

### 面向包管理器的安装：使用 `DESTDIR`（非常不常见）

```console
$ ./configure --prefix=/opt/petsc/my-root-petsc-install
$ make
$ make install DESTDIR=/tmp/petsc-pkg
```

打包 `/tmp/petsc-pkg`。然后应将软件包安装到 `/opt/petsc/my-root-petsc-install`

### 使用 `--prefix` 进行多次安装（参见 `DESTDIR`）

在配置时，为每组不同选项指定不同的 `--prefix` 位置。例如：

```console
$ ./configure --prefix=/opt/petsc/petsc-3.26.0-mpich --with-mpi-dir=/opt/mpich
$ make
$ make install [DESTDIR=/tmp/petsc-pkg]
$ ./configure --prefix=/opt/petsc/petsc-3.26.0-openmpi --with-mpi-dir=/opt/openmpi
$ make
$ make install [DESTDIR=/tmp/petsc-pkg]
```

### 原地安装

PETSc 库和生成的包含文件被放置在当前目录 `$PETSC_ARCH` 下的子目录中，该目录可由用户提供，例如：

```console
$ export PETSC_ARCH=arch-debug
$ ./configure
$ make
$ export PETSC_ARCH=arch-opt
$ ./configure --some-optimization-options
$ make
```

或

```console
$ ./configure PETSC_ARCH=arch-debug
$ make
$ ./configure --some-optimization-options PETSC_ARCH=arch-opt
$ make
```

如果未提供，`configure` 将自动生成唯一值（仅适用于非 `--prefix` 的原地配置）。

```console
$ ./configure
$ make
$ ./configure --with-debugging=0
$ make
```

（在 Apple macOS 机器上）生成目录 `$PETSC_DIR/arch-darwin-c-debug` 和 `$PETSC_DIR/arch-darwin-c-opt`。

## 在需要交叉编译器或作业调度器的机器上安装

在需要使用作业调度器或批处理提交来运行作业的系统上，使用 `configure` 选项 `--with-batch`。**在此类系统上，make check 选项将无法工作**。

- 您必须首先确保已为要使用的编译器等内容加载了适当的模块。通常编译器会自动提供给您，无需提供 `--with-cc=XXX` 等。有关这些主题的信息，请查阅此类系统的文档和本地支持。
- 在此类系统上，通常不应使用 `--with-blaslapack-dir` 或 `--download-fblaslapack`，因为系统会自动提供这些（有时必须先加载适当的模块）。
- 某些软件包的 `--download-package` 选项在这些系统上无法工作，例如 [HDF5]。因此，您必须使用模块加载这些软件包，并使用 `--with-package` 配置该软件包。
- 由于在这些系统上构建 {ref}`external packages <doc_externalsoftware>` 通常既麻烦又缓慢，我们建议仅使用您工作所需的配置软件包安装 PETSc，而不要安装额外内容。

(doc_config_tau)=

## 使用 TAU 插桩包安装

[TAU] 和 [PDT] 必须单独安装。将 `TAU_MAKEFILE` 设置为所需 TAU 配置的 makefile，并使用匹配的 `tau_cc.sh` 包装器。将下面的 `/path/to/tau` 和架构目录替换为您的安装：

```console
$ export TAU_MAKEFILE=/path/to/tau/x86_64/lib/Makefile.tau-mpi-pdt
$ ./configure CC=/path/to/tau/x86_64/bin/tau_cc.sh --with-fc=0 PETSC_ARCH=arch-tau
```

(doc_config_accel)=

## 安装 PETSc 以使用 GPU 和加速器

PETSc 能够利用 GPU 和某些加速器库，但其中一些需要额外的 `configure` 选项。

(doc_config_accel_openmp)=

### `OpenMP`

使用 `--with-openmp` 可允许在 OpenMP 应用程序中使用 PETSc；这还会为 PETSc 使用 `--download-xxx` 构建的所有软件包启用 OpenMP。如果您的应用程序从 OpenMP 线程内调用 PETSc，则还应使用 `--with-threadsafety`。

使用 `--with-openmp-kernels` 可让部分 PETSc 数值例程利用 OpenMP 加速计算。这需要 `--with-openmp`。

注意，在 MPI 代码中使用 OpenMP 时必须谨慎，以防 OpenMP 线程过多而导致核心过载。

(doc_config_accel_cuda)=

### [CUDA]

:::{important}
使用 [CUDA] 加速代码**必须**有 NVIDIA GPU。请查阅 <https://developer.nvidia.com/cuda-gpus>，确认您的机器具有支持 [CUDA] 的 GPU。
:::

在 Linux 上——请验证 [^id12] 已安装与 CUDA 兼容的 [NVIDIA 驱动程序](https://www.nvidia.com/en-us/drivers)。

对于在 Microsoft Windows 上结合 [WSL] 进行的实验性 CUDA 构建，请先按照 NVIDIA 的 [CUDA on WSL 指南](https://docs.nvidia.com/cuda/wsl-user-guide/) 安装 CUDA。如果您有在 WSL 下使用 CUDA 构建 PETSc 的经验，欢迎通过 <mailto:petsc-maint@mcs.anl.gov> 提供反馈。更多详细信息请参阅错误报告 {ref}`documentation <doc_creepycrawly>`。

大多数情况下，您只需传入配置选项 `--with-cuda`；请参阅该仓库的 {download}`CUDA configuration example <../../config/examples/arch-ci-linux-cuda-latest.py>`。

GPU 功耗与能耗监控（`-log_view_gpu_energy`，`-log_view_gpu_energy_meter`）需要 NVML
（NVIDIA 管理库，`libnvidia-ml`），NVIDIA 驱动程序在运行时提供该库。链接它会使 PETSc 库即使在没有 GPU 的机器上也依赖该驱动程序，因此默认关闭；请传入 `--with-cuda-nvml=1`（CUDA 12.2 或更高版本）以启用。

PETSc 的 CUDA 构建目前仅适用于 Linux。Windows/WSL 构建不在 PETSc 的已测试配置范围内。macOS 不支持 CUDA 构建：[NVIDIA 在 CUDA 10.2 之后终止了对 macOS 的支持](https://docs.nvidia.com/cuda/archive/10.2/cuda-toolkit-release-notes/index.html)，而 CUDA 10.2 低于 PETSc 支持的最低 CUDA 版本。

使用 CUDA 的示例带有 .cu 后缀；请参阅 `$PETSC_DIR/src/snes/tutorials/ex47cu.cu`。

(doc_config_accel_kokkos)=

### [Kokkos]

大多数情况下，您只需传入配置选项 `--download-kokkos` 和 `--download-kokkos-kernels`，以及 `--with-cuda`、`--with-hip`、`--with-sycl` 或 `--with-openmp` 之一。若要使用 Kokkos C++ Threads 后端，请使用 `--download-kokkos-cxx-std-threads`；或者不选择任何后端以使用串行版 [Kokkos]。有关某些安装方式各自要求的进一步参考，请参阅 {ref}`CUDA installation documentation <doc_config_accel_cuda>`、{ref}`OpenMP installation documentation <doc_config_accel_openmp>`。

在用户层使用 [Kokkos] 的示例带有 .kokkos.cxx 后缀；请参阅 `src/snes/tutorials/ex3k.kokkos.cxx`。更多示例通过选项数据库使用 [Kokkos]；可使用 `grep -r -l "requires:.*kokkos_kernels" src/` 搜索它们。

(doc_config_accel_opencl)=

### 旧版 [OpenCL]/[ViennaCL] 支持

[ViennaCL] 已不再积极开发。对于新的启用加速器的安装，建议优先使用支持 CUDA、HIP、SYCL 或 OpenMP 的 [Kokkos]。ViennaCL 接口仍可供现有应用程序使用。

ViennaCL 需要 [OpenCL] 共享库和头文件。Linux 包管理器通常将头文件放在名为 `opencl-headers` 或类似名称的包中。

使用 `configure` 并搭配 `--download-viennacl` 运行；请参阅仓库的 {download}`ViennaCL configuration example <../../config/examples/arch-ci-linux-viennacl.py>`。

(doc_emcc)=

## 安装以使用 Emscripten 在浏览器中运行

可以使用 <https://emscripten.org> 在浏览器中运行 PETSc 应用程序；有关安装 Emscripten 的说明，请参见 <https://emscripten.org/docs/getting_started/downloads.html>。运行

```console
$  ./configure --with-cc=emcc --with-cxx=0 --with-fc=0 --with-ranlib=emranlib --with-ar=emar --with-shared-libraries=0 --download-f2cblaslapack=1 --with-mpi=0 --with-batch
```

例如，应用程序可以使用以下方式进行编译：

```console
$  make ex19.html
```

链接规则可在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/lib/petsc/conf/rules">lib/petsc/conf/rules></a> 中找到

(doc_config_hpc)=

## 在大型 DOE 系统上安装

我们的 [GitLab Wiki](https://gitlab.com/petsc/petsc/-/wikis/Installing-and-Running-on-Large-Scale-Systems) 上有一些说明，可能有助于在大规模系统上安装和运行 PETSc。另请注意 `config/examples` 中的配置示例。

```{rubric} Footnotes
```

[^id9]: 所有 MPI 实现都提供用于编译 MPI 代码的便捷脚本，这些脚本内部调用常规编译器，通常命名为 `mpicc`、`mpicxx` 和 `mpif90`。我们称这些脚本为“MPI 编译器包装器”。

[^id10]: 这两个软件包提供的功能略有不同（尽管大部分重叠），只有同时安装这两个软件包才能充分利用这些功能。

[^id11]: Apple 为其系统提供定制版的 `clang` 和 `clang++`。要使用未经修改的 LLVM 项目 `clang` 和 `clang++`，请通过 brew 安装它们。

[^id12]: 要在 Linux 上验证与 CUDA 兼容的 Nvidia 驱动程序——请运行实用程序 `nvidia-smi`——它应显示当前安装的 Nvidia 驱动程序版本及其支持的最高 CUDA 版本。

[blas/lapack]: https://www.netlib.org/lapack/lug/node11.html [cuda]: https://developer.nvidia.com/cuda-toolkit [cygwin]: https://www.cygwin.com/ [essl]: https://www.ibm.com/support/knowledgecenter/en/SSFHY8/essl_welcome.html [hdf5]: https://www.hdfgroup.org/solutions/hdf5/ [hypre]: https://computing.llnl.gov/projects/hypre-scalable-linear-solvers-multigrid-methods [安装说明]: https://docs.open-mpi.org/en/main/launching-apps/prerequisites.html [kokkos]: https://github.com/kokkos/kokkos [metis]: https://github.com/KarypisLab/METIS [mkl]: https://software.intel.com/content/www/us/en/develop/tools/oneapi/components/onemkl.html [mkl link line advisor]: https://software.intel.com/content/www/us/en/develop/articles/intel-mkl-link-line-advisor.html [模块]: https://www.alcf.anl.gov/support-center/theta/compiling-and-linking-overview-theta-thetagpu [mpich]: https://www.mpich.org/ [mumps]: https://mumps-solver.org/ [open mpi]: https://www.open-mpi.org/ [opencl]: https://www.khronos.org/opencl/ [parmetis]: https://github.com/KarypisLab/PARMETIS [pdt]: https://www.cs.uoregon.edu/research/pdt/home.php [superlu]: https://portal.nersc.gov/project/sparse/superlu/ [superlu_dist]: https://github.com/xiaoyeli/superlu_dist [tau]: https://www.cs.uoregon.edu/research/tau/home.php [viennacl]: https://github.com/viennacl/viennacl-dev [wsl]: https://learn.microsoft.com/windows/wsl/install

