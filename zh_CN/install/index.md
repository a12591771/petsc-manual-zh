(doc_install)=

# 安装

:::{note}
PETSc 可通过多种包管理器获取。取决于您的具体需求（例如有限地使用 {any}`external packages <doc_externalsoftware>`），它们可能是安装 PETSc 的最简便方式。请始终确认包管理器提供的是足够新的 PETSc 发行版，并支持您所需的外部软件包。某些包管理器为 PETSc 的复数版本安装提供单独的软件包。

- Archlinux <https://aur.archlinux.org/packages/petsc>
- Conda：<https://anaconda.org/conda-forge/petsc>：`conda install -c conda-forge petsc`
- Debian：<https://packages.debian.org/petsc-dev>：`sudo apt install petsc-dev`
- E4S: <https://e4s.io/download.html>
- Fedora：<https://packages.fedoraproject.org/pkgs/petsc/petsc>：`sudo yum install petsc-mpich-devel`
- Homebrew：<https://formulae.brew.sh/formula/petsc>：`brew install petsc`
- MacPorts：<https://ports.macports.org/port/petsc>：`sudo port install petsc`
- MSYS2（Windows）<https://packages.msys2.org/base/mingw-w64-petsc>
- openSUSE <https://software.opensuse.org/package/petsc>
- Python：<https://pypi.org/project/petsc>：`python -m pip install petsc petsc4py`
- Slackware：<https://slackbuilds.org/repository/15.0/academic/petsc/?search=petsc>
- Spack：<https://spack.io>：- 调试安装 - `spack install petsc +debug`
    - 优化安装 -`spack install petsc cflags='-g -O3 -march=native -mtune=native' fflags='-g -O3 -march=native -mtune=native'  cxxflags='-g -O3 -march=native -mtune=native'`
    - 安装部分外部软件包 - `spack install petsc +superlu-dist +metis +hypre +hdf5`
    - 列出可用变体（配置） - `spack info petsc`
- Ubuntu：<https://packages.ubuntu.com/petsc-dev>：`sudo apt install petsc-dev`
:::

有关设置 PETSc 安装的信息和教程。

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

