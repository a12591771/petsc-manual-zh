(tut_install)=

# 快速入门教程

## QQTW（西部最快速入门）

在已安装 MPI 和 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) 的系统上，{ref}`download <doc_download>` PETSc 并使用以下命令构建：

```console
$ ./configure
$ make all check
```

或者指定编译器，并让 PETSc 下载和安装 [MPICH](https://www.mpich.org/) 和 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) [^blas]（如果机器上尚未安装）：

```console
$ ./configure --with-cc=gcc --with-cxx=g++ --with-fc=gfortran --download-mpich --download-fblaslapack
$ make all check
```

不需要 Fortran？使用 `--with-fortran-bindings=0` 可缩短构建时间。如果你不使用会用到 Fortran 的 {ref}`external packages <doc_externalsoftware>`（例如，[MUMPS](https://mumps-solver.org/) 需要 Fortran），可以使用 `--with-fc=0` 进一步加快构建速度。

::: {admonition} 遇到问题？
1. 阅读 `configure` 输出的错误消息！
2. 阅读 `./configure --help` 的帮助信息。
3. 参阅 {ref}`configuration faq <doc_config_faq>`（例如，在没有 Fortran 编译器的情况下构建 PETSc）。
4. 遇到 `make` 问题？只需复制/粘贴 `make` 命令，该命令由 `configure` 打印

   ：页脚，包括任何 `$PETSC_DIR` 和 `$PETSC_ARCH` 选项。它可能类似于：
   ```
   xxx=========================================================================xxx
   Configure stage complete. Now build PETSc libraries with:
   make PETSC_DIR=/path/to/petsc PETSC_ARCH=arch-darwin-c-debug all
   xxx=========================================================================xxx
   ```
5. 请查看 {ref}`bug-reporting <doc_creepycrawly>` 一节。
:::

______________________________________________________________________

(tut_install_prereq)=

## 前置条件

:::{important}
本教程假定用户具备使用命令行界面（CLI，即“从终端”）浏览系统的基本知识。作为一个可编程求解器套件，PETSc 没有前端图形用户界面，因此这里的所有教程示例几乎都只使用终端。

尽管本教程会提供所有必要的命令，但不会解释并非由 PETSc 直接实现的命令的用法或语法。如果您不熟悉命令行，或希望重温相关知识，建议查阅有关基本 [Unix](https://www.tutorialspoint.com/unix/index.htm) 和 [shell](https://www.tutorialspoint.com/unix/shell_scripting.htm) 用法的教程。
:::

开始之前，请确保已安装以下前置条件并保持最新：

- [make](https://www.gnu.org/software/make/)
- [python3](https://www.python.org/) [^id5]
- C 编译器（例如 [gcc](https://gcc.gnu.org/) 或 [clang](https://clang.llvm.org/)）
- [可选] Fortran 编译器（例如 [gfortran](https://gcc.gnu.org/wiki/GFortran)）
- [可选] [git](https://git-scm.com/)

确保编译器已正确安装 [^id6]（即功能正常且位于您的 `$PATH` 中）非常重要。要测试编译器，请运行以下命令：

```console
$ printf '#include<stdio.h>\nint main(){printf("cc OK!\\n");}' > t.c && cc t.c && ./a.out && rm -f t.c a.out
```

:::{note}
虽然建议您安装功能正常的 C++ 和 Fortran 编译器，但默认状态下运行 PETSc 并不直接需要它们。如果编译器功能正常，PETSc 将在配置阶段自动找到它们，不过自行测试它们总是有用的。

```console
$ printf '#include<iostream>\nint main(){std::cout<<"c++ OK!"<<std::endl;}' > t.cpp && c++ t.cpp && ./a.out && rm -f t.cpp a.out
$ printf 'program t\nprint"(a)","gfortran OK!"\nend program' > t.f90 && gfortran t.f90 && ./a.out && rm -f t.f90 a.out
```
:::

如果编译器工作正常，每条命令都应在命令行上打印出 `<compiler_name> OK!`。

(tut_install_download)=

## 下载源代码

更多详细信息请参阅 {ref}`download documentation <doc_download>`。

安装完所有依赖项后，导航到机器上的合适目录，并使用 git 将最新版本的 PETSc 库拉取到您的机器上。以下命令将在当前目录内创建一个名为 "petsc" 的目录，并检索仓库的最新发布分支。

```console
$ mkdir ~/projects
$ cd ~/projects
$ git clone -b release https://gitlab.com/petsc/petsc
$ cd petsc
```

:::{note}
如果 Git 不可用，可以下载发布版 tar 包。更多详细信息请参阅 {ref}`download documentation <doc_download>`。
:::

:::{Warning}
**必须**将 PETSc 安装在其路径不包含以下任何特殊字符的目录中：

\~ ! @ # \$ % ^ & * ( ) \` ; < > ? , [ ] { } ' " | （包括空格！）

虽然 PETSc 具备处理这些错误的能力，但其他已安装的依赖项可能没有这么好的保护。
:::

下载过程可能需要几分钟才能完成。成功运行此命令应产生类似的输出：

```console
$ git clone -b release https://gitlab.com/petsc/petsc.git petsc
Cloning into 'petsc'...
remote: Enumerating objects: 862597, done.
remote: Counting objects: 100% (862597/862597), done.
remote: Compressing objects: 100% (197622/197622), done.
remote: Total 862597 (delta 660708), reused 862285 (delta 660444)
Receiving objects: 100% (862597/862597), 205.11 MiB | 3.17 MiB/s, done.
Resolving deltas: 100% (660708/660708), done.
Updating files: 100% (7748/7748), done.
$ cd petsc
$ git pull # Not strictly necessary, but nice to check
Already up to date.
```

(tut_install_config)=

## 配置

更多详细信息请参阅 {ref}`install documentation <doc_config_faq>`。

接下来，需要使用 `configure` 针对您的系统和特定选项配置 PETSc。在此阶段，用户可以指定确切的参数来自定义其 PETSc 安装。常见的配置选项有：

- {ref}`Specifying different compilers. <doc_config_compilers>`
- {ref}`Specifying different MPI implementations. <doc_config_mpi>`
- 启用 [CUDA](https://developer.nvidia.com/cuda-toolkit)、[HIP](https://rocm.docs.amd.com/)、[Kokkos](https://github.com/kokkos/kokkos)、[SYCL](https://www.khronos.org/sycl/) 或 OpenMP {ref}`support <doc_config_accel>`。
- {ref}`Specifying options <doc_config_blaslapack>` 用于 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html)。
- {ref}`Specifying external packages <doc_config_externalpack>` 用于使用或自动下载。PETSc 可以自动下载并安装广泛的其他支持软件。
- 设置各种已知的机器参数供 PETSc 使用，例如已知的整数大小、内存对齐或额外的编译器标志。

:::{important}
您必须在此阶段指定所有配置选项。为了将来启用其他选项或软件包，您必须以类似方式重新配置 PETSc 安装并启用这些选项。

要获取可用选项的完整列表，请调用

```console
$ ./configure --help
```
:::

所有 PETSc 选项和标志均遵循标准 CLI 格式 `--option-string=<value>` 或 `--option-string`，其中 `<value>` 通常为 `1`（表示 true）或 `0`（表示 false），或目录路径。目录路径必须是绝对路径（即从机器根目录开始的完整路径），但可以接受环境变量作为输入。

从 `$PETSC_DIR` 调用以下 `configure` 命令来配置 PETSc，并下载和安装 [MPICH](https://www.mpich.org/) 以及 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) [^blas] [参考实现](https://bitbucket.org/petsc/pkg-fblaslapack/src/master/) 到您的系统上。

```console
$ ./configure --download-mpich --download-fblaslapack
```

PETSc 将开始配置并打印进度。成功的 `configure` 输出通常具有以下总体结构：

```text
===============================================================================
          Configuring PETSc to compile on your system
===============================================================================
TESTING: configureSomething from PETSc.something(config/PETSc/configurescript.py:lineNUM)
===============================================================================
          Trying to download MPICH_DOWNLOAD_URL for MPICH
===============================================================================
===============================================================================
          Running configure on MPICH; this may take several minutes
===============================================================================
===============================================================================
          Running make on MPICH; this may take several minutes
===============================================================================
===============================================================================
          Running make install on MPICH; this may take several minutes
===============================================================================
===============================================================================
          Trying to download FBLASLAPACK_URL for FBLASLAPACK
===============================================================================
===============================================================================
          Compiling FBLASLAPACK; this may take several minutes
===============================================================================
===============================================================================
          Trying to download SOWING_DOWNLOAD_URL for SOWING
===============================================================================
===============================================================================
          Running configure on SOWING; this may take several minutes
===============================================================================
===============================================================================
          Running make on SOWING; this may take several minutes
===============================================================================
===============================================================================
          Running make install on SOWING; this may take several minutes
===============================================================================
Compilers:
  C Compiler:   Location information and flags
  C++ Compiler: Location information and flags
.
.
.
MPI:
     Includes: Include path
Other Installed Packages:
.
.
.
PETSc:
     PETSC_ARCH: {YOUR_PETSC_ARCH}
     PETSC_DIR:  {YOUR_PETSC_DIR}
.
.
.
.

xxx=========================================================================xxx
Configure stage complete. Now build PETSc libraries with (gnumake build):
make PETSC_DIR=/your/petsc/dir PETSC_ARCH=your-petsc-arch all
xxx=========================================================================xxx
```

(tut_install_compile)=

## 编译

成功配置后，使用 `make` 命令从源代码构建二进制文件。此阶段可能需要几分钟，并且由于 PETSc 是并行编译的，将消耗大量系统资源。

```console
$ make all check
```

成功的 `make` 将提供如下结构的输出：

```text
-----------------------------------------
PETSC_VERSION_RELEASE
.
.
.
-----------------------------------------
#define SOME_PETSC_VARIABLE
.
.
.
-----------------------------------------
Installed Compiler, Package, and Library Information
.
.
.
=========================================
       FC arch-darwin-c-debug/obj/src/sys/ftn-mod/petscsysmod.o
       FC arch-darwin-c-debug/obj/src/sys/fsrc/somefort.o
       .
       .
       .
       FC arch-darwin-c-debug/obj/src/snes/ftn-mod/petscsnesmod.o
       FC arch-darwin-c-debug/obj/src/ts/ftn-mod/petsctsmod.o
       FC arch-darwin-c-debug/obj/src/tao/ftn-mod/petsctaomod.o
  CLINKER arch-darwin-c-debug/lib/libpetsc.PETSC_MAJOR.PETSC_MINOR.PETSC_PATCH.dylib
 DSYMUTIL arch-darwin-c-debug/lib/libpetsc.PETSC_MAJOR.PETSC_MINOR.PETSC_PATCH.dylib
gmake[2]: Leaving directory '/your/petsc/dir'
gmake[1]: Leaving directory '/your/petsc/dir'
=========================================
Running test examples to verify correct installation
Using PETSC_DIR=/your/petsc/dir and PETSC_ARCH=your-petsc-arch
C/C++ example src/snes/tutorials/ex19 run successfully with 1 MPI process
C/C++ example src/snes/tutorials/ex19 run successfully with 2 MPI processes
Fortran example src/snes/tutorials/ex5f run successfully with 1 MPI process
Completed test examples
```

(tut_install_fin)=

## 恭喜！

您现在拥有可正常工作的 PETSc 安装，可以开始使用该库了！

```{rubric} Footnotes
```

[^id5]: 不再支持 python2。

[^id6]: 如果您缺少这些依赖项中的任何一项，或希望更新它们，请从各自网站下载并安装最新版本，或使用您首选的包管理器进行更新。例如，对于 macOS，请参见 {any}`doc_macos_install`。

[^blas]: 本教程中安装的 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) 软件包是 [参考实现](https://bitbucket.org/petsc/pkg-fblaslapack/src/master/)，是让 PETSc 运行起来的合适起点，但通常不如更优化的库性能好。有关详细信息，请参见 {ref}`library guide <ch_blas_lapack_avail_libs>`。

