(doc_config_faq)=

# 配置 PETSc

:::{important}
从代码仓库获取 PETSc，或下载最新的 tar 包：{ref}`下载文档 <doc_download>`。

安装步骤详解请参见 {ref}`快速入门教程 <tut_install>`。
:::

```{contents} 目录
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

如果某个系统还没有对应的 `configure` 脚本，或者 `examples` 目录中的脚本已经过时，欢迎将建议发送至 <mailto:petsc-maint@mcs.anl.gov>。有关如何报告问题的更多信息，请参见 {ref}`问题报告文档 <doc_creepycrawly>`。
:::

- 如果本地没有安装 Fortran 编译器或 [MPICH](https://www.mpich.org/)，且只打算用 C 调用 PETSc：

  ```console
  $ ./configure --with-cc=gcc --with-cxx=0 --with-fc=0 --download-f2cblaslapack --download-mpich
  ```

- 与上例相同，但将 PETSc 安装到用户指定的目录（`prefix`）：

  ```console
  $ ./configure --prefix=/path/to/petsc-install --with-cc=gcc --with-cxx=0 --with-fc=0 --download-f2cblaslapack --download-mpich
  ```

- 如果 [BLAS/LAPACK] 和 MPI 已安装在系统或编译器的默认位置（在大多数 Linux 发行版中，MPI 源码包含在 `-devel` 软件包中），且可通过 `$PATH` 找到 `mpicc`、`mpif90` 和 `mpiexec`，则无需为 `configure` 指定其他选项。

  ```console
  $ ./configure
  ```

- 如果 [BLAS/LAPACK] 和 MPI 已安装在已知的用户目录中，请使用：

  ```console
  $ ./configure --with-blaslapack-dir=/usr/local/blaslapack --with-mpi-dir=/usr/local/mpich
  ```

  或

  ```console
  $ ./configure --with-blaslapack-dir=/usr/local/blaslapack --with-cc=/usr/local/mpich/bin/mpicc --with-fc=/usr/local/mpich/bin/mpif90 --with-mpiexec=/usr/local/mpich/bin/mpiexec
  ```

:::{admonition} 注意
:class: yellow

configure 选项 `CFLAGS`、`CXXFLAGS` 和 `FFLAGS` 会覆盖 PETSc 默认使用的大部分编译标志，通常不建议这样做。若要在默认标志的基础上追加选项，请改用 `COPTFLAGS`、`CXXOPTFLAGS` 和 `FOPTFLAGS`（对所有 `./configure` 调用均适用）。`CUDAFLAGS`、`HIPFLAGS` 和 `SYCLFLAGS` 也同理。
:::

:::{admonition} 注意
:class: yellow

使用 `--with-mpi-dir` 时，不要再指定 `--with-cc`、`--with-fc` 等选项，以便从 mpi-dir 中找到 `mpicc`/`mpif90`。
:::

- 构建 PETSc 的复数版本（使用 C++ 编译器）：

  ```console
  $ ./configure --with-cc=gcc --with-fc=gfortran --with-cxx=g++ --with-clanguage=cxx --download-fblaslapack --download-mpich --with-scalar-type=complex
  ```

- 安装两个 PETSc 变体：一个使用 GNU 编译器，另一个使用 Intel 编译器。每次构建都指定不同的 `$PETSC_ARCH`。关于安装多个 PETSc 版本的更多建议，请参见 {ref}`文档 <doc_multi>`：

  ```console
  $ ./configure PETSC_ARCH=linux-gnu --with-cc=gcc --with-cxx=g++ --with-fc=gfortran --download-mpich
  $ make PETSC_ARCH=linux-gnu all test
  $ ./configure PETSC_ARCH=linux-oneapi --with-cc=icx --with-cxx=icpx --with-fc=ifx --download-mpich --with-blaslapack-dir=/usr/local/mkl
  $ make PETSC_ARCH=linux-oneapi all test
  ```

(doc_config_compilers)=

## 编译器

:::{important}
如果未指定编译器，`configure` 会按以下顺序在用户的 `$PATH` 中查找可用的 MPI 编译器或常规编译器：

1. `mpicc`/`mpicxx`/`mpif90`
2. `gcc`/`g++`/`gfortran`
3. `cc`/`CC` 等。
:::

- 分别使用选项 `--with-cc`/`--with-cxx`/`--with-fc` 指定 C、C++ 和 Fortran 编译器：

  ```console
  $ ./configure --with-cc=gcc --with-cxx=g++ --with-fc=gfortran
  ```

:::{important}
最好使用 MPI 编译器包装器 [^id9]。可以指定 `--with-cc=mpicc`，也可以指定 `--with-mpi-dir`（不要同时指定 `--with-cc=gcc`）：

```console
$ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
```

也可以使用以下方式配置（不要指定 `--with-cc=gcc`）：

```console
$ ./configure --with-mpi-dir=/path/to/mpich
```

有关如何选择特定的 MPI 编译器包装器，或指定 MPI 编译器包装器所使用的编译器，请参见 {any}`doc_config_mpi`。
:::

- 如果没有可用的 Fortran 编译器，或不需要 Fortran 编译器，请使用以下选项将其禁用：

  ```console
  $ ./configure --with-fc=0
  ```

- 如果没有可用的 C++ 编译器，或不需要 C++ 编译器，请使用以下选项将其禁用：

  ```console
  $ ./configure --with-cxx=0
  ```

`configure` 默认以调试模式构建 PETSc。要切换到优化模式，可使用选项 `--with-debugging=0`。建议为调试版和优化版使用不同的 `$PETSC_ARCH`，例如 `arch-debug` 和 `arch-opt`。这样，只需更改 `$PETSC_ARCH` 的值，就能在调试代码和进行性能测试之间切换。详情请参见{ref}`多套安装 <doc_multi>`。

此外，还可以通过 `COPTFLAGS`、`FOPTFLAGS` 和 `CXXOPTFLAGS` 选项指定更合适的优化标志。例如，使用 GNU 编译器时，可以设置以下优化标志：

```console
$ ./configure --with-cc=gcc --with-cxx=g++ --with-fc=gfortran --with-debugging=0 COPTFLAGS='-O3 -march=native -mtune=native' CXXOPTFLAGS='-O3 -march=native -mtune=native' FOPTFLAGS='-O3 -march=native -mtune=native' --download-mpich
```

:::{warning}
对于某些编译器组合，`configure` 无法检测其所需的编译器库。此时，可通过 `LIBS` 选项指定额外的系统库或编译器库：

```console
$ ./configure --LIBS='-ldl /usr/lib/libm.a'
```
:::

(doc_config_externalpack)=

## 外部软件包

:::{admonition} 注意
:class: yellow

[BLAS/LAPACK] 是唯一**必需的**{ref}`外部软件包 <doc_externalsoftware>`（当然，编译器和 `make` 等构建工具除外）。如果只进行串行计算，PETSc 无需 MPI 支持也能构建和运行。

对于与 PETSc 配合使用的{ref}`外部软件包 <doc_externalsoftware>`，我们强烈建议让 PETSc 下载并安装，而不是先自行安装。这样可以确保：

- 这些软件包使用与 PETSc 相同的编译器和编译选项构建，从而能够协同工作。
- 安装的软件包版本与 PETSc **兼容**。自行安装的软件包可能与 PETSc 不兼容，原因可能是版本不匹配，也可能是需要额外打补丁才能与 PETSc 配合使用。
- 有些软件包所需的错误修复、可移植性补丁或依赖项升级尚未纳入上游发布版本，因此自行安装的版本可能无法与 PETSc 良好配合。
:::

PETSc 为各种 {ref}`外部软件包 <doc_externalsoftware>` 提供接口。在 PETSc 应用程序中，可以选择使用 [HYPRE]、[MUMPS] 等外部求解器。

PETSc 的 `configure` 可以下载并安装这些 {ref}`外部软件包 <doc_externalsoftware>`。如果软件包已安装，`configure` 也可以检测并使用它们。

如果你位于防火墙之后，无法通过代理下载，或者网络速度很慢，请使用附加选项 `--with-packages-download-dir=/path/to/dir`。使用此选项后，`configure` 会列出所有需要下载的软件包 URL。你可以将这些软件包下载到某个目录中（不要解压文件），然后让 `configure` 使用这些本地副本，而不是直接从互联网下载。

可以使用以下选项，通过 `configure` 下载或安装 {ref}`外部软件包 <doc_externalsoftware>`。

- `--download-PACKAGENAME`：下载并安装指定的软件包，使 PETSc 能够使用它。**这是将外部软件包与 PETSc 配合使用的推荐方法**：

  ```console
  $ ./configure --download-fblaslapack --download-mpich
  ```

- `--download-PACKAGENAME=/path/to/PACKAGENAME.tar.gz`：如果 `configure` 因网络或防火墙问题无法自动下载软件包，可以通过其他方式获取该软件包，例如在另一台机器上使用 wget、curl 或 scp。下载归档文件后，可使用此选项将文件路径传给 `configure`。`configure` 会安装该软件包，并使用它配置 PETSc：

  ```console
  $ ./configure --download-mpich=/path/to/mpich.tar.gz
  ```

- `--with-PACKAGENAME-dir=/path/to/dir`：如果外部软件包已安装，请使用此选项将其位置告知 `configure`。`configure` 会尝试在该位置查找并使用相关库文件。通常，此路径是软件包的顶层安装目录：

  ```console
  $ ./configure --with-mpi-dir=/path/to/mpich
  ```

- `--with-PACKAGENAME-include=/path/to/include/dir` 和 `--with-PACKAGENAME-lib=LIBRARYLIST`：通常，只需指定软件包的头文件目录和库列表，就能完整指定该软件包。如果软件包已安装，可以用这两个选项将其位置告知 `configure`。例如：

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
- 运行 `./configure --help` 可查看 {ref}`外部软件包 <doc_externalsoftware>` 列表及相应的附加选项（例如，MPICH 可使用 `--with-mpiexec`）。
- 对于同一个软件包，通常应采用上述某一种安装方式，不要混用（例如，应避免同时使用 `--with-mpi-dir` 和 `--with-mpi-include`）。
- 某些软件包可能不支持某些选项，例如 `--download-PACKAGENAME` 或 `--with-PACKAGENAME-dir`；在 Microsoft Windows 等平台上，这些选项也可能无法正常使用。遇到这种情况，建议使用 `--with-PACKAGENAME-include` 和 `--with-PACKAGENAME-lib`。
:::

- `--with-packages-build-dir=PATH`：默认情况下，外部软件包会解压到 `$PETSC_DIR/$PETSC_ARCH/externalpackages`，并在该目录中构建。也可以指定其他目录，用于解压和构建这些软件包。

(doc_config_blaslapack)=

## BLAS/LAPACK

这些软件包提供 PETSc 所需的一些基本数值计算内核。`configure` 会自动在若干标准位置查找 [BLAS/LAPACK]；在大多数系统上，无需在 `configure` 命令中指定 [BLAS/LAPACK] 的相关信息。

可以使用以下选项，让 `configure` 自动下载并安装 [BLAS/LAPACK]：

- 存在 Fortran 编译器时：

  ```console
  $ ./configure --download-fblaslapack
  ```

- 或者，在不使用 Fortran 编译器的情况下配置，即指定 `--with-fc=0`：

  ```console
  $ ./configure --download-f2cblaslapack
  ```

也可以使用其他选项，例如以下任一选项：

```console
$ ./configure --with-blaslapack-lib=libsunperf.a
$ ./configure --with-blas-lib=libblas.a --with-lapack-lib=liblapack.a
$ ./configure --with-blaslapack-dir=/soft/com/packages/intel/13/079/mkl
```

### Intel MKL

Intel 通过 [MKL] 库提供 [BLAS/LAPACK]。可以在 PETSc 的 `configure` 命令中使用 `--with-blaslapack-dir=$MKLROOT` 或 `--with-blaslapack-dir=/soft/com/packages/intel/13/079/mkl` 指定 MKL。如果此选项不起作用，可以使用 Intel [MKL Link Line Advisor]，根据所用编译器确定正确的库列表，再通过 `configure` 选项 `--with-blaslapack-lib` 指定。在非 Intel CPU 上使用 Intel MKL 时，可以通过一种变通方法强制 MKL 选择经过优化的代码路径。详情请参见 {ref}`相关说明 <ch_blas_lapack_mkl_on_amd>`。

### IBM ESSL

遗憾的是，IBM 的 [ESSL] 未提供某些软件包（如 [SuperLU]）所需的全部 [BLAS/LAPACK] 例程，尤其缺少 slamch、dlamch 和 xerbla。遇到这种情况，建议使用 `--download-fblaslapack`，而不要使用 [ESSL]。如果仍希望使用 [ESSL]，请参见 <https://www.pdc.kth.se/hpc-services>。

(doc_config_mpi)=

## MPI

消息传递接口（MPI）为 PETSc 提供并行计算能力。

系统上可能已经安装了 MPI。IBM、Intel、NVIDIA 和 Cray 均提供自己的 MPI 实现；Linux 和 macOS 的包管理器也提供 MPICH 和 Open MPI 这两种开源实现。如果系统尚未安装 MPI，可以使用以下选项让 PETSc 的 `configure` 自动下载并安装。

- [MPICH]：

  ```console
  $ ./configure --download-mpich
  ```
  如果同时指定 `--with-cuda` 或 `--with-hip`，MPICH 会自动构建为 GPU 感知版本。


- [Open MPI]：

  ```console
  $ ./configure --download-openmpi
  ```
  如果同时指定 `--with-cuda`，Open MPI 会自动构建为 CUDA 感知版本。要构建支持 ROCm 的 Open MPI，则需指定 `--with-hip` 和 `--download-ucx`；也可以通过 `--with-ucx-dir=<DIR>` 指定预先构建且启用了 ROCm 的 UCX。


- 不使用 MPI：

  ```console
  $ ./configure --with-mpi=0
  ```

- 使用已安装的 MPI：

  ```console
  $ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
  ```

- Intel MPI 库提供针对不同编译器的 MPI 编译器包装器。

  GNU 编译器：`gcc`、`g++`、`gfortran`：

  ```console
  $ ./configure --with-cc=mpigcc --with-cxx=mpigxx --with-fc=mpif90
  ```

  “旧版”Intel 编译器：`icc`、`icpc` 和 `ifort`：

  ```console
  $ ./configure --with-cc=mpiicc --with-cxx=mpiicpc --with-fc=mpiifort
  ```

  这些包装器可能无法与某些版本的 Intel MPI 库配合使用。遇到这种情况，请使用

  ```console
  $ export I_MPI_CC=icc && export I_MPI_CXX=icpc && export I_MPI_F90=ifort
  $ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
  ```

- “新版”oneAPI Intel 编译器：`icx`、`icpx` 和 `ifx`：

  ```console
  $ ./configure --with-cc=mpiicx --with-cxx=mpiicpx --with-fc=mpiifx
  ```

  它们可能无法与某些版本的 Intel MPI 配合使用。遇到这种情况，请使用：

  ```console
  $ export I_MPI_CC=icx && export I_MPI_CXX=icpx && export I_MPI_F90=ifx
  $ ./configure --with-cc=mpicc --with-cxx=mpicxx --with-fc=mpif90
  ```

- 在 Cray 系统上，加载相应的 MPI 模块后，常规编译器 `cc`、`CC` 和 `ftn` 会自动充当 MPI 编译器包装器。

  ```console
  $ ./configure --with-cc=cc --with-cxx=CC --with-fc=ftn
  ```

- 也可以不指定 MPI 编译器包装器，而改为提供 MPI 安装目录。MPI 编译器包装器应位于该目录的 `bin` 子目录中；此时无需另行指定 `--with-cc` 等选项：

  ```console
  $  ./configure --with-mpi-dir=/absolute/path/to/mpi/install/directory
  ```

- 要控制 `mpicc`、`mpicxx` 和 `mpif90` 使用的编译器，可以设置对应 MPI 库的环境变量。Intel MPI、MPICH 和 Open MPI 对应的变量分别为：

  ```console
  $ export I_MPI_CC=c_compiler && export I_MPI_CXX=c++_compiler && export I_MPI_F90=fortran_compiler
  $ export MPICH_CC=c_compiler && export MPICH_CXX=c++_compiler && export MPICH_FC=fortran_compiler
  $ export OMPI_CC=c_compiler && export OMPI_CXX=c++_compiler && export OMPI_FC=fortran_compiler
  ```

  然后使用：

  ```console
  $ ./configure --with-cc=mpicc --with-fc=mpif90 --with-cxx=mpicxx
  ```

  除非绝对必要，否则建议不要使用这些环境变量。它们很容易被忘记，也可能在设置后被遗忘，进而导致意外行为。

  还应避免使用 `--with-cc="mpicc -cc=icx"` 语法——这可能破坏某些构建（例如使用 CMake 的外部软件包）。

  :::{note}
  Intel 环境变量 `I_MPI_CC`、`I_MPI_CXX` 和 `I_MPI_F90` 还会影响与特定编译器对应的 MPI 编译器包装器 `mpigcc`、`mpigxx`、`mpif90`、`mpiicx`、`mpiicpx`、`mpiifx`、`mpiicc`、`mpiicpc` 和 `mpiifort` 的行为。某些模块可能会自动设置这些变量，因此务必确认使用的是所需的编译器。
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

或者在运行由 [Open MPI] 编译的代码时：

```text
error while loading shared libraries: libmpi.so.0: cannot open shared object file: No such file or directory
```

(doc_macos_install)=

## 在 macOS 上安装

在 macOS 上进行开发时，我们建议**同时**安装 Apple Xcode 图形界面开发环境（从 Apple macOS 商店安装）和 Xcode 命令行工具 [^id10]。安装命令如下：

```console
$ xcode-select --install
```

Apple 提供的编译器是 `clang` 和 `clang++` [^id11]。Apple 也提供 `/usr/bin/gcc`，但它实际上是指向 `clang` 编译器的链接，并非 GNU 编译器。

我们还建议安装包管理器 [Homebrew](https://brew.sh/)。安装 `gfortran` 可使用以下命令：

```console
$ brew update
$ brew list            # Show all packages installed through brew
$ brew upgrade         # Update packages already installed through brew
$ brew install gcc
```

这会安装 `gfortran`、`gcc` 和 `g++`。Homebrew 还提供带版本号后缀的编译器名称，例如 `gfortran-MAJOR`、`gcc-MAJOR` 和 `g++-MAJOR`。

升级 macOS 后，通常需要通过 Apple 的标准软件更新系统更新 Xcode 图形界面开发环境或 Xcode 命令行工具。

每次升级 macOS 或 Xcode 后，最好都更新 `brew`（使用 `brew upgrade`）。升级后，有时 `gfortran` 或其依赖项可能无法正常工作。若要重新构建 Homebrew 环境，可先将已安装的软件包记录到 `Brewfile`，再将其卸载并重新安装：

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

默认情况下，PETSc 会原地安装，库文件保留在编译 PETSc 时使用的目录中。对于跟踪 PETSc Git 仓库 `main` 或 `release` 分支的应用程序开发者，这种方式尤其方便：更新后重新构建既快又省事。

:::{note}
库文件和头文件位于 `$PETSC_DIR/$PETSC_ARCH/lib` 和 `$PETSC_DIR/$PETSC_ARCH/include`。
:::

### 使用 `--prefix` 进行异地安装

要将库文件和头文件安装到其他位置，请使用 `--prefix` 选项。

```console
$ ./configure --prefix=/path/to/petsc-install --some-other-options
```

库文件和头文件将分别位于 `/path/to/petsc-install/lib` 和 `/path/to/petsc-install/include`。

### 安装到系统目录（**不推荐**，较少见）

:::{warning}
绝不要以 root 身份对任何软件包运行 `configure` 或 `make`。**这样做风险自负**。
:::

如果要将 PETSc 安装到 `/usr/local` 或 `/opt` 等需要 root 权限的常见系统目录，建议先为 PETSc 创建一个目录，并将其所有权交给普通用户；随后以**普通（非 root）用户**身份安装 PETSc：

```console
$ sudo mkdir /opt/petsc
$ sudo chown user:group /opt/petsc
$ cd "$PETSC_DIR"
$ ./configure --prefix=/opt/petsc/my-root-petsc-install --some-other-options
$ make
$ make install
```

### 使用 `DESTDIR` 为包管理器制作安装包（极少见）

```console
$ ./configure --prefix=/opt/petsc/my-root-petsc-install
$ make
$ make install DESTDIR=/tmp/petsc-pkg
```

将 `/tmp/petsc-pkg` 打包。安装此软件包后，文件将位于 `/opt/petsc/my-root-petsc-install`。

### 使用 `--prefix` 安装多个版本（参见 `DESTDIR`）

每次运行 `configure` 时，都应为不同的配置选项指定不同的 `--prefix`。例如：

```console
$ ./configure --prefix=/opt/petsc/petsc-3.26.0-mpich --with-mpi-dir=/opt/mpich
$ make
$ make install [DESTDIR=/tmp/petsc-pkg]
$ ./configure --prefix=/opt/petsc/petsc-3.26.0-openmpi --with-mpi-dir=/opt/openmpi
$ make
$ make install [DESTDIR=/tmp/petsc-pkg]
```

### 就地安装

PETSc 库和生成的头文件会放在 `$PETSC_DIR` 下名为 `$PETSC_ARCH` 的子目录中。用户可以指定该目录，例如：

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

如果未指定 `PETSC_ARCH`，`configure` 会自动生成一个唯一值（仅适用于不使用 `--prefix` 的就地配置）。

```console
$ ./configure
$ make
$ ./configure --with-debugging=0
$ make
```

在 Apple macOS 上，将生成 `$PETSC_DIR/arch-darwin-c-debug` 和 `$PETSC_DIR/arch-darwin-c-opt` 两个目录。

## 在需要交叉编译或使用作业调度器的机器上安装

在需要通过作业调度器或批处理系统运行作业的机器上，使用 `configure` 选项 `--with-batch`。**在这类系统上，`make check` 无法运行**。

- 首先，确保已加载所需编译器等工具对应的环境模块。编译器通常会自动提供，因此无需指定 `--with-cc=XXX` 等选项。有关详情，请查阅相关系统的文档或咨询本地技术支持。
- 这类系统通常会自动提供 BLAS 和 LAPACK，因此一般不应使用 `--with-blaslapack-dir` 或 `--download-fblaslapack`（有时需要先加载相应的环境模块）。
- 某些软件包的 `--download-package` 选项在这类系统上无法使用，例如 [HDF5]。因此，必须通过环境模块加载这些软件包，并使用 `--with-package` 选项配置 PETSc。
- 在这类系统上构建 {ref}`外部软件包 <doc_externalsoftware>` 往往既费时又不便，因此建议配置并安装工作所需的软件包即可，无需安装额外的软件包。

(doc_config_tau)=

## 使用 TAU 插桩包安装

[TAU] 和 [PDT] 必须单独安装。将 `TAU_MAKEFILE` 设为所需 TAU 配置对应的 makefile，并使用相应的 `tau_cc.sh` 包装器。请将下面示例中的 `/path/to/tau` 和架构目录替换为您的实际安装路径：

```console
$ export TAU_MAKEFILE=/path/to/tau/x86_64/lib/Makefile.tau-mpi-pdt
$ ./configure CC=/path/to/tau/x86_64/bin/tau_cc.sh --with-fc=0 PETSC_ARCH=arch-tau
```

(doc_config_accel)=

## 安装 PETSc 以使用 GPU 和加速器

PETSc 可以利用 GPU 和某些加速器库，但使用其中一些功能需要额外的 `configure` 选项。

(doc_config_accel_openmp)=

### `OpenMP`

使用 `--with-openmp` 可使 PETSc 能够在 OpenMP 应用程序中运行；此外，PETSc 通过 `--download-xxx` 构建的所有软件包也会启用 OpenMP。如果应用程序在 OpenMP 线程中调用 PETSc，还应使用 `--with-threadsafety`。

使用 `--with-openmp-kernels` 可让 PETSc 的部分数值例程通过 OpenMP 加速计算。此选项要求同时启用 `--with-openmp`。

注意，在 MPI 代码中使用 OpenMP 时必须谨慎，以防 OpenMP 线程过多而导致核心过载。

(doc_config_accel_cuda)=

### [CUDA]

:::{important}
使用 [CUDA] 加速代码**必须**配备 NVIDIA GPU。请查阅 <https://developer.nvidia.com/cuda-gpus>，确认您的机器配备了支持 [CUDA] 的 GPU。
:::

在 Linux 上，请验证 [^id12] 已安装兼容 CUDA 的 [NVIDIA 驱动程序](https://www.nvidia.com/en-us/drivers)。

在 Microsoft Windows 上通过 [WSL] 进行实验性 CUDA 构建时，请先按照 NVIDIA 的 [CUDA on WSL 指南](https://docs.nvidia.com/cuda/wsl-user-guide/) 安装 CUDA。如果您有在 WSL 下使用 CUDA 构建 PETSc 的经验，欢迎通过 <mailto:petsc-maint@mcs.anl.gov> 提供反馈。更多信息请参阅错误报告{ref}`文档 <doc_creepycrawly>`。

大多数情况下，只需传入配置选项 `--with-cuda`；请参阅仓库中的 {download}`CUDA 配置示例 <../../config/examples/arch-ci-linux-cuda-latest.py>`。

GPU 功耗和能耗监控（`-log_view_gpu_energy`、`-log_view_gpu_energy_meter`）需要 NVML（NVIDIA 管理库，`libnvidia-ml`）。该库由 NVIDIA 驱动程序在运行时提供。启用链接后，即使在没有 GPU 的机器上，PETSc 库也会依赖该驱动程序，因此默认不启用。要启用此功能，请传入 `--with-cuda-nvml=1`（要求 CUDA 12.2 或更高版本）。

PETSc 的 CUDA 构建目前仅适用于 Linux。Windows/WSL 构建不属于 PETSc 已测试的配置。macOS 不支持 CUDA 构建：[NVIDIA 在 CUDA 10.2 之后终止了对 macOS 的支持](https://docs.nvidia.com/cuda/archive/10.2/cuda-toolkit-release-notes/index.html)，而该版本低于 PETSc 支持的最低 CUDA 版本。

使用 CUDA 的示例文件以 `.cu` 为后缀；请参阅 `$PETSC_DIR/src/snes/tutorials/ex47cu.cu`。

(doc_config_accel_kokkos)=

### [Kokkos]

大多数情况下，只需传入配置选项 `--download-kokkos` 和 `--download-kokkos-kernels`，再从 `--with-cuda`、`--with-hip`、`--with-sycl` 和 `--with-openmp` 中选择一个。若要使用 Kokkos C++ Threads 后端，请使用 `--download-kokkos-cxx-std-threads`；若不选择任何后端，则使用串行版 [Kokkos]。有关相应安装方式的具体要求，请参阅 {ref}`CUDA installation documentation <doc_config_accel_cuda>` 和 {ref}`OpenMP installation documentation <doc_config_accel_openmp>`。

用户代码中使用 [Kokkos] 的示例带有 .kokkos.cxx 后缀；请参阅 `src/snes/tutorials/ex3k.kokkos.cxx`。还有一些示例通过选项数据库使用 [Kokkos]；可运行 `grep -r -l "requires:.*kokkos_kernels" src/` 搜索这些示例。

(doc_config_accel_opencl)=

### 旧版 [OpenCL]/[ViennaCL] 支持

[ViennaCL] 已不再积极开发。对于新安装的加速器支持，建议优先使用支持 CUDA、HIP、SYCL 或 OpenMP 的 [Kokkos]。ViennaCL 接口仍可供现有应用程序使用。

ViennaCL 需要 [OpenCL] 共享库和头文件。Linux 包管理器通常将头文件放在名为 `opencl-headers` 或类似名称的包中。

使用 `configure --download-viennacl` 进行配置；请参阅仓库中的 {download}`ViennaCL 配置示例 <../../config/examples/arch-ci-linux-viennacl.py>`。

(doc_emcc)=

## 使用 Emscripten 在浏览器中运行

PETSc 应用程序可以通过 <https://emscripten.org> 在浏览器中运行。有关安装 Emscripten 的说明，请参阅 <https://emscripten.org/docs/getting_started/downloads.html>。运行

```console
$  ./configure --with-cc=emcc --with-cxx=0 --with-fc=0 --with-ranlib=emranlib --with-ar=emar --with-shared-libraries=0 --download-f2cblaslapack=1 --with-mpi=0 --with-batch
```

例如，可通过以下命令编译应用程序：

```console
$  make ex19.html
```

链接规则见 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/lib/petsc/conf/rules">lib/petsc/conf/rules></a>。

(doc_config_hpc)=

## 在 DOE 大型计算系统上安装

我们的 [GitLab Wiki](https://gitlab.com/petsc/petsc/-/wikis/Installing-and-Running-on-Large-Scale-Systems) 提供了一些说明，可帮助你在大型计算系统上安装和运行 PETSc。`config/examples` 目录中也有一些配置示例。

```{rubric} Footnotes
```

[^id9]: 所有 MPI 实现都提供便于编译 MPI 程序的脚本；这些脚本会在内部调用常规编译器，通常名为 `mpicc`、`mpicxx` 和 `mpif90`。本文将这些脚本称为“MPI 编译器包装器”。

[^id10]: 这两个软件包提供的功能略有差异，但大部分功能重叠。只有同时安装这两个软件包，才能充分利用其全部功能。

[^id11]: Apple 为其系统提供了定制版的 `clang` 和 `clang++`。若要使用未经修改的 LLVM 项目版本，请通过 brew 安装 `clang` 和 `clang++`。

[^id12]: 在 Linux 上，可运行 `nvidia-smi` 检查 NVIDIA 驱动程序是否兼容 CUDA。该工具会显示当前安装的驱动程序版本，以及它支持的最高 CUDA 版本。

[blas/lapack]: https://www.netlib.org/lapack/lug/node11.html
[cuda]: https://developer.nvidia.com/cuda-toolkit
[cygwin]: https://www.cygwin.com/
[essl]: https://www.ibm.com/support/knowledgecenter/en/SSFHY8/essl_welcome.html
[hdf5]: https://www.hdfgroup.org/solutions/hdf5/
[hypre]: https://computing.llnl.gov/projects/hypre-scalable-linear-solvers-multigrid-methods
[installation instructions]: https://docs.open-mpi.org/en/main/launching-apps/prerequisites.html
[kokkos]: https://github.com/kokkos/kokkos
[metis]: https://github.com/KarypisLab/METIS
[mkl]: https://software.intel.com/content/www/us/en/develop/tools/oneapi/components/onemkl.html
[mkl link line advisor]: https://software.intel.com/content/www/us/en/develop/articles/intel-mkl-link-line-advisor.html
[modules]: https://www.alcf.anl.gov/support-center/theta/compiling-and-linking-overview-theta-thetagpu
[mpich]: https://www.mpich.org/
[mumps]: https://mumps-solver.org/
[open mpi]: https://www.open-mpi.org/
[opencl]: https://www.khronos.org/opencl/
[parmetis]: https://github.com/KarypisLab/PARMETIS
[pdt]: https://www.cs.uoregon.edu/research/pdt/home.php
[superlu]: https://portal.nersc.gov/project/sparse/superlu/
[superlu_dist]: https://github.com/xiaoyeli/superlu_dist
[tau]: https://www.cs.uoregon.edu/research/tau/home.php
[viennacl]: https://github.com/viennacl/viennacl-dev
[wsl]: https://learn.microsoft.com/windows/wsl/install

