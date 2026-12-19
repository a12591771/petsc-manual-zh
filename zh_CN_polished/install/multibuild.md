(doc_multi)=

# 管理 PETSc 安装

有时需要同时安装多个构建版本的 PETSc。例如，可以同时拥有 `arch-darwin-opt` 和 `arch-darwin-debug`，只需更改 `$PETSC_ARCH` 环境变量，就能在高度优化的性能版本和调试版本之间切换。

## 环境变量 `$PETSC_DIR` 和 `$PETSC_ARCH`

:::{note}
完全使用自有 makefile 的应用程序无需设置 `$PETSC_DIR` 或 `$PETSC_ARCH`。

`$PETSC_ARCH` 仅用于原地安装。异地安装请参见 {ref}`documentation <doc_config_install>`。
:::

PETSc 的 makefile 使用 `$PETSC_DIR` 和 `$PETSC_ARCH`（仅适用于原地安装）来确定编译示例或应用程序代码时所用的 PETSc 目录和配置。这两个变量可以设为环境变量，也可以在命令行中指定：

- 为 bash 设置环境变量（可写入 `~/.bashrc` 或 `~/.bash_profile`）：

  ```console
  $ export PETSC_DIR=/absolute/path/to/petsc
  $ export PETSC_ARCH=linux-gnu-c-debug
  ```

- 为 csh/tcsh 设置环境变量（可写入 `~/.cshrc`）：

  ```console
  $ setenv PETSC_DIR /absolute/path/to/petsc
  $ setenv PETSC_ARCH linux-gnu-c-debug
  ```

- 在命令行（bash）中指定变量，以构建 `$PETSC_DIR/src/ts/tutorials` 目录中的示例：

  ```console
  $ PETSC_ARCH=linux-gnu-c-debug make PETSC_DIR=/absolute/path/to/petsc ex1
  ```

`$PETSC_DIR` 应指向 PETSc 的安装位置。异地安装时，它是 `--prefix` 指定的目录；原地安装时，它是运行 `configure` 的目录。

(doc_multi_confcache)=

## 配置缓存

首次构建 PETSc 前，必须先运行 `configure`。除其他工作外，它还会识别计算环境的关键特征：

- 操作系统类型
- 可用编译器及其位置和版本
- 常见系统头文件的位置
- 常见系统库的位置
- 系统是否支持某些指令类型（例如 AVX）
- 以及其他信息……

连续运行 `configure` 时，它需要检查的许多信息都可能发生变化，但也有一些信息极少改变。因此，`configure` 可以安全地缓存这些值，并在后续运行时重用，从而缩短配置所需的时间。PETSc 在判断是否需要重新构建通过它安装的软件包时，也会使用类似的缓存机制。

:::{note}
`configure` 的缓存机制非常有用，但通常会采取谨慎策略。如果系统发生的变化可能影响某个软件包或程序的编译方式，`configure` 就会自动重新构建该软件。

如果要强制 `configure` 不使用任何缓存值，可在配置 PETSc 时添加 `--force` 选项：

```console
$ ./configure --some-args --force
```

但请注意，此选项只会禁用 `configure` 自身的缓存，不会禁用其他可能正在使用的缓存机制，例如 [CCache](https://ccache.dev/)。
:::

:::{admonition} 注意
:class: yellow

如果仍怀疑问题是由 `configure` 的缓存引起，或有缺陷的 `configure` 导致了文件损坏，可以使用最后手段 `--with-clean`。该选项会在运行 `configure` 之前，**永久删除** `$PETSC_DIR/$PETSC_ARCH` 下的所有构建文件，包括已安装的软件包，相当于彻底清空该目录。此过程中唯一保留的是 `reconfigure` 脚本：

```console
$ ./configure --many-args --with-clean
```
:::

## 重新配置

出于{ref}`上文 <doc_multi_confcache>`所述原因，成功运行 `configure` 后，系统会自动生成脚本 `$PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py`（下文简称 `reconfigure`）。该脚本可用来以原有参数重新运行 `configure`。此外，`reconfigure` 还会始终在 `configure` 参数中显式指定 `PETSC_ARCH`，因此无需指定要重新配置的 PETSc 安装。

例如，执行以下 `configure` 命令：

```console
$ ./configure --download-mpich --download-fblaslapack --with-debugging=1
```

生成的 `reconfigure` 脚本如下：

```python
#!/path/to/python3
if __name__ == '__main__':
  import sys
  import os
  sys.path.insert(0, os.path.abspath('config'))
  import configure
  configure_options = [
    '--download-mpich',
    '--download-fblaslapack',
    '--with-debugging=1',
    'PETSC_ARCH=arch-darwin-c-debug',
  ]
  configure.petsc_configure(configure_options)
```

若要使用相同参数再次运行此 `configure`，只需执行：

```console
$ $PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py
```

:::{Note}
`reconfigure` 脚本还提供了一项强大功能：可以追加新的 `configure` 选项，也可以更改已有选项的值。如果您已通过 PETSc 安装了许多 {ref}`外部软件包 <doc_externalsoftware>`，并希望再安装一个，这项功能尤其有用。

只需像调用常规 `configure` 一样调用 `reconfigure`，并传入要添加的命令行参数。假设某个 PETSc 安装使用了以下参数（这些参数会显示在 `reconfigure` 脚本中）：

```python
#!/path/to/python3
if __name__ == '__main__':
  import sys
  import os
  sys.path.insert(0, os.path.abspath('config'))
  import configure
  configure_options = [
    '--download-mpich',
    '--download-fblaslapack',
    '--with-debugging=1',
    'PETSC_ARCH=arch-darwin-c-debug',
  ]
  configure.petsc_configure(configure_options)
```

然后像调用常规 `configure` 一样，为它传入新的参数：

```console
$ $PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py --download-zlib
```

这会将 [zlib](https://zlib.net/) 安装到该 `reconfigure` 脚本对应的 `$PETSC_ARCH` 目录中。
:::

首次配置并构建 PETSc 时，系统会自动生成 `reconfigure` 脚本。对于打算经常重新构建的每个 `$PETSC_ARCH`，将对应的脚本符号链接到 `$PETSC_DIR` 中会很方便：

```console
$ ln -s $PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py $PETSC_DIR/
```

## 更新或重新安装 PETSc

如果你使用 PETSc 的 main 分支或某个发布分支，可以运行以下命令更新库：

```console
$ git pull
$ make libs
```

通常这样就能完成更新。如果编译 Fortran 存根时出错，还需要运行：

```console
$ make fortranbindings
```

