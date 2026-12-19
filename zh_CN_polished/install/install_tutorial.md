(tut_install)=

# 快速入门教程

## QQTW（西部最快速入门）

在已安装 MPI 和 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) 的系统上，{ref}`下载 <doc_download>` PETSc，然后运行以下命令进行构建：

```console
$ ./configure
$ make all check
```

或者，指定编译器，并让 PETSc 下载和安装 [MPICH](https://www.mpich.org/) 和 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) [^blas]（如果机器上尚未安装这些软件）：

```console
$ ./configure --with-cc=gcc --with-cxx=g++ --with-fc=gfortran --download-mpich --download-fblaslapack
$ make all check
```

不需要 Fortran？使用 `--with-fortran-bindings=0` 可以缩短构建时间。如果不使用需要 Fortran 的 {ref}`外部软件包 <doc_externalsoftware>`（例如，需要 Fortran 的 [MUMPS](https://mumps-solver.org/)），还可以使用 `--with-fc=0` 进一步加快构建速度。

:::{admonition} 遇到问题？
1. 仔细阅读 `configure` 输出的错误信息！
2. 查看 `./configure --help` 中的帮助信息。
3. 参阅 {ref}`配置常见问题 <doc_config_faq>`（例如，了解如何在没有 Fortran 编译器的情况下构建 PETSc）。
4. 遇到 `make` 问题？复制并粘贴 `configure` 输出的 `make` 命令：

   : 输出末尾会显示该命令，其中可能包含 `$PETSC_DIR` 和 `$PETSC_ARCH` 选项。命令示例如下：
   ```
   xxx=========================================================================xxx
   Configure stage complete. Now build PETSc libraries with:
   make PETSC_DIR=/path/to/petsc PETSC_ARCH=arch-darwin-c-debug all
   xxx=========================================================================xxx
   ```
5. 请参阅 {ref}`错误报告 <doc_creepycrawly>` 一节。
:::

______________________________________________________________________

(tut_install_prereq)=

## 前置条件

:::{important}
本教程假定您具备使用命令行界面（CLI，即“在终端中”）浏览系统的基本知识。PETSc 是一套可编程的求解器软件，没有前端图形用户界面，因此本教程中的示例几乎都通过终端操作。

本教程会提供所需的全部命令，但不会讲解 PETSc 未直接实现的命令的用法或语法。如果您不熟悉命令行，或想复习相关知识，可以查阅有关 [Unix](https://www.tutorialspoint.com/unix/index.htm) 和 [shell](https://www.tutorialspoint.com/unix/shell_scripting.htm) 基础用法的教程。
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

如果编译器工作正常，每条命令都应在命令行中输出 `<compiler_name> OK!`。

(tut_install_download)=

## 下载源代码

更多详情请参阅 {ref}`下载文档 <doc_download>`。

安装好所有依赖项后，进入本机上合适的目录，并使用 git 获取 PETSc 的最新版本。以下命令会在当前目录下创建 `petsc` 目录，并克隆仓库的最新发布分支。

```console
$ mkdir ~/projects
$ cd ~/projects
$ git clone -b release https://gitlab.com/petsc/petsc
$ cd petsc
```

:::{note}
如果无法使用 Git，也可以下载发布版 tar 包。更多详情请参阅 {ref}`下载文档 <doc_download>`。
:::

:::{Warning}
**务必**将 PETSc 安装在路径不含以下任何特殊字符的目录中：

\~ ! @ # \$ % ^ & * ( ) \` ; < > ? , [ ] { } ' " |（包括空格！）

PETSc 能够处理这些特殊字符，但其他已安装的依赖项未必也能妥善处理。
:::

下载过程可能需要几分钟。命令成功运行后，输出应与以下内容类似：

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

更多详情请参阅 {ref}`安装文档 <doc_config_faq>`。

接下来，使用 `configure` 根据您的系统和具体需求配置 PETSc。您可以在此阶段指定参数，自定义 PETSc 的安装。常见的配置选项包括：

- {ref}`指定其他编译器 <doc_config_compilers>`。
- {ref}`指定其他 MPI 实现 <doc_config_mpi>`。
- 启用 [CUDA](https://developer.nvidia.com/cuda-toolkit)、[HIP](https://rocm.docs.amd.com/)、[Kokkos](https://github.com/kokkos/kokkos)、[SYCL](https://www.khronos.org/sycl/) 或 OpenMP {ref}`支持 <doc_config_accel>`。
- 为 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) {ref}`设置选项 <doc_config_blaslapack>`。
- {ref}`指定要使用或自动下载的外部软件包 <doc_config_externalpack>`。PETSc 可以自动下载并安装多种辅助软件。
- 设置 PETSc 可用的各类已知机器参数，例如整数类型的大小、内存对齐方式或额外的编译器标志。

:::{important}
必须在此阶段指定所有配置选项。日后若要启用其他选项或软件包，必须以类似方式重新配置 PETSc，并启用相应选项。

要查看所有可用选项，请运行：

```console
$ ./configure --help
```
:::

PETSc 的所有选项和标志均采用标准命令行格式：`--option-string=<value>` 或 `--option-string`。其中，`<value>` 通常为 `1`（表示 true）、`0`（表示 false）或目录路径。目录路径必须是绝对路径（即从计算机根目录开始的完整路径），也可以使用环境变量指定。

在 `$PETSC_DIR` 目录下运行以下 `configure` 命令，即可配置 PETSc，并下载和安装 [MPICH](https://www.mpich.org/) 以及 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) [^blas] [参考实现](https://bitbucket.org/petsc/pkg-fblaslapack/src/master/)：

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
配置阶段已完成。现在运行以下命令编译 PETSc 库（gnumake build）：
make PETSC_DIR=/your/petsc/dir PETSC_ARCH=your-petsc-arch all
xxx=========================================================================xxx
```

(tut_install_compile)=

## 编译

配置成功后，使用 `make` 命令从源代码构建程序。此阶段可能需要几分钟；由于 PETSc 会并行编译，因此会占用大量系统资源。

```console
$ make all check
```

`make` 成功完成后，输出大致如下：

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

```{rubric} 脚注
```

[^id5]: 不再支持 Python 2。

[^id6]: 如果缺少这些依赖项，或想要更新它们，可以从各自的网站下载并安装最新版本，也可以使用首选的包管理器进行更新。例如，在 macOS 上，请参见 {any}`doc_macos_install`。

[^blas]: 本教程安装的 [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) 软件包是一个[参考实现](https://bitbucket.org/petsc/pkg-fblaslapack/src/master/)，适合作为运行 PETSc 的起点，但其性能通常不如经过优化的库。详情请参见 {ref}`library guide <ch_blas_lapack_avail_libs>`。

