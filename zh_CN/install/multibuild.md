(doc_multi)=

# 维护您的 PETSc 安装

有时，安装多个同时构建的 PETSc 版本会很有用，例如您可能同时有一个 `arch-darwin-opt` 和一个 `arch-darwin-debug`。这样只需更改 `$PETSC_ARCH` 环境变量，就能运行代码的高度优化性能版本或调试版本。

## 环境变量 `$PETSC_DIR` 和 `$PETSC_ARCH`

:::{note}
完全提供自己的 makefile 的应用程序不需要使用 `$PETSC_DIR` 或 `$PETSC_ARCH`

`$PETSC_ARCH` 仅适用于原地安装。对于异地安装，请参见 {ref}`documentation <doc_config_install>`。
:::

`$PETSC_DIR` 和 `$PETSC_ARCH`（仅用于原地安装）由 PETSc 的 makefile 使用，用于指明编译示例或应用程序代码时应使用哪个 PETSc 目录和配置。这些变量既可以设置为环境变量，也可以在命令行中指定：

- 为 bash 指定环境变量（可在 `~/.bashrc` 或 `~/.bash_profile` 中指定）：

  ```console
  $ export PETSC_DIR=/absolute/path/to/petsc
  $ export PETSC_ARCH=linux-gnu-c-debug
  ```

- 为 csh/tcsh 指定环境变量（可在 `~/.cshrc` 中指定）：

  ```console
  $ setenv PETSC_DIR /absolute/path/to/petsc
  $ setenv PETSC_ARCH linux-gnu-c-debug
  ```

- 在命令行（bash）中指定变量，以便在 `$PETSC_DIR/src/ts/tutorials` 中构建示例：

  ```console
  $ PETSC_ARCH=linux-gnu-c-debug make PETSC_DIR=/absolute/path/to/petsc ex1
  ```

`$PETSC_DIR` 应指向 PETSc 安装的位置。对于异地安装，这是 `--prefix` 的位置。对于原地安装，则是运行 `configure` 时所在的目录。

(doc_multi_confcache)=

## 配置缓存

首次构建 PETSc 时，必须先运行 `configure`，它会（除其他作用外）识别计算环境的关键特征：

- 操作系统的类型
- 可用的编译器及其位置和版本
- 常见系统头文件的位置
- 常见系统库的位置
- 系统是否支持某些指令类型（例如 AVX）
- 以及更多内容……

尽管 `configure` 必须检查的许多内容在连续的 `configure` 调用之间可能会发生变化，但有些内容极不可能（甚至几乎不会）改变。因此，`configure` 可以安全地缓存并在后续的 `configure` 运行中重用这些值，从而帮助加快这一耗时过程。在确定是否重新构建通过 PETSc 安装的各种软件包时，也会使用类似的系统。

:::{note}
`configure` 使用的缓存系统虽然非常有用，但通常偏于谨慎。如果系统中发生了可能合理改变软件包/程序编译方式的变更，`configure` 会自动为您重新构建该软件。

如果您希望强制 `configure` 不使用任何缓存值，可以在配置 PETSc 安装时使用 `--force` 选项：

```console
$ ./configure --some-args --force
```

但请记住，这只会禁用 `configure` 的缓存，而不会禁用可能正在使用的其他缓存机制，例如 [CCache](https://ccache.dev/)。
:::

::: {admonition} 注意
:class: yellow

如果仍怀疑是 `configure` 缓存导致了问题，或者怀疑故障的 `configure` 导致了某些损坏，可以采用最后手段 `--with-clean`。在运行 `configure` 之前，这会**永久删除** `$PETSC_DIR/$PETSC_ARCH` 下的所有构建文件（包括已安装的软件包），相当于“彻底清理”。此过程中唯一会保留的是 `reconfigure` 脚本：

```console
$ ./configure --many-args --with-clean
```
:::

## 重新配置

基于{ref}`above <doc_multi_confcache>`中列出的原因，成功完成`configure`后，系统会自动为你生成`$PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py`（下文简称`reconfigure`）脚本。`reconfigure`是以相同参数重复执行原始`configure`命令的简便方式。此外，`reconfigure`还会始终在`configure`参数中显式指定`PETSC_ARCH`，因此无需指定要重新配置哪个 PETSc 安装。

例如，运行以下 `configure`：

```console
$ ./configure --download-mpich --download-fblaslapack --with-debugging=1
```

将得到以下 `reconfigure`：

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

若要使用相同参数重新运行此 `configure`，只需执行：

```console
$ $PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py
```

:::{Note}
`reconfigure` 脚本还提供了一个额外且强大的工具，即能够以追加方式设置新的 `configure` 选项，同时还能更改先前 `configure` 选项的值！如果您已经通过 PETSc 安装了许多 {ref}`external packages <doc_externalsoftware>`，并希望再安装一个，这会特别有用。

只需调用 `reconfigure`，并提供任何额外的命令行参数，就像它是常规的 `configure` 一样。假设某个 PETSc 安装使用了以下参数（在 `reconfigure` 脚本中表示）：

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

然后用新参数调用它：

```console
$ $PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py --download-zlib
```

会将 [zlib](https://zlib.net/) 安装到该 `reconfigure` 的主目录 `$PETSC_ARCH` 中。
:::

虽然在你第一次 `configure` 并构建 PETSc 时会自动完成此操作，但将 `reconfigure` 脚本（针对你打算经常重新构建的每个 `$PETSC_ARCH`）符号链接到你的 `$PETSC_DIR` 中会很有用：

```console
$ ln -s $PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py $PETSC_DIR/
```

## 更新或重新安装 PETSc

如果你跟踪 PETSc 的 main 或 release 分支，可以使用以下命令更新库：

```console
$ git pull
$ make libs
```

大多数情况下这会奏效；如果出现与编译 Fortran 存根相关的错误，还需要执行：

```console
$ make fortranbindings
```

