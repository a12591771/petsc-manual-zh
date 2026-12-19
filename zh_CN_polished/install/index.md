(doc_install)=

# 安装

:::{note}
PETSc 可通过多种包管理器安装。如果您的需求较为简单（例如只需使用少量 {any}`外部软件包 <doc_externalsoftware>`），通过包管理器安装可能是最简便的选择。
请务必确认包管理器提供的 PETSc 版本足够新，并支持您所需的外部软件包。某些包管理器还提供 PETSc 复数版本的独立安装包。


- Archlinux <https://aur.archlinux.org/packages/petsc>
- Conda：<https://anaconda.org/conda-forge/petsc>
  : `conda install -c conda-forge petsc`
- Debian：<https://packages.debian.org/petsc-dev>
  : `sudo apt install petsc-dev`
- E4S：<https://e4s.io/download.html>
- Fedora：<https://packages.fedoraproject.org/pkgs/petsc/petsc>
  : `sudo yum install petsc-mpich-devel`
- Homebrew：<https://formulae.brew.sh/formula/petsc>
  : `brew install petsc`
- MacPorts：<https://ports.macports.org/port/petsc>
  : `sudo port install petsc`
- MSYS2（Windows）：<https://packages.msys2.org/base/mingw-w64-petsc>
- openSUSE：<https://software.opensuse.org/package/petsc>
- Python：<https://pypi.org/project/petsc>
  : `python -m pip install petsc petsc4py`
- Slackware：<https://slackbuilds.org/repository/15.0/academic/petsc/?search=petsc>
- Spack：<https://spack.io>
  : - 调试版安装 - `spack install petsc +debug`
    - 优化版安装 -`spack install petsc cflags='-g -O3 -march=native -mtune=native' fflags='-g -O3 -march=native -mtune=native'  cxxflags='-g -O3 -march=native -mtune=native'`
    - 安装时启用部分外部软件包 - `spack install petsc +superlu-dist +metis +hypre +hdf5`
    - 列出可用变体（配置选项） - `spack info petsc`
- Ubuntu：<https://packages.ubuntu.com/petsc-dev>
  : `sudo apt install petsc-dev`
:::

PETSc 安装配置相关信息与教程。

```{toctree}
:maxdepth: 2

download
install_tutorial
install
windows
multibuild
external_software
license
```

