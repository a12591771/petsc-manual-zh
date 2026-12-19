(ch_versionchecking)=

# 检查 PETSc 版本

PETSc 版本由`$PETSC_DIR/include/petscversion.h`中的三个宏定义：
`PETSC_VERSION_MAJOR`、`PETSC_VERSION_MINOR`和`PETSC_VERSION_SUBMINOR`。

shell 命令`make getversion`或`$PETSC_DIR/lib/petsc/bin/petscversion`会输出 PETSc 版本。

```console
$ $PETSC_DIR/lib/petsc/bin/petscversion <eq,gt,lt,ge,le> major.minor<.subminor>
```

可在 Makefile、CMake 文件、configure 脚本等文件中添加测试，以确保 PETSc 版本与应用程序兼容。例如：

> ```console
> $ $PETSC_DIR/lib/petsc/bin/petscversion eq 3.22
> ```

如果 PETSc 版本为 3.22（修订版本号不限），则返回 1。而

```console
$ $PETSC_DIR/lib/petsc/bin/petscversion ge 3.21
```

如果 PETSc 版本为 3.21 或更高，则返回 1。

尽管我们尽量避免更改 PETSc API，但有时仍不可避免。因此，我们提供了一些工具，帮助应用程序适应这些更改，保持稳健。

## 在配置或构建时

该命令

```console
$ $PETSC_DIR/lib/petsc/bin/petscversion eq xxx.yyy[.zzz]
```

如果PETSc版本与`xxx.yyy[.zzz]`匹配，该命令输出1；否则输出0。对于`lt`、`le`、`gt`和`ge`，用法也类似。这样，应用程序的配置脚本、`makefile`或`CMake`文件就能在开始编译代码之前检查PETSc版本是否与应用程序兼容。

## 编译期间

C预处理宏

- `PETSC_VERSION_EQ(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_LT(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_LE(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_GT(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_GE(MAJOR,MINOR,SUBMINOR)`

可在源代码中使用这些宏，根据PETSc版本选择不同的代码路径，或在版本不满足要求时触发错误。

## 运行时

运行时可调用以下函数获取PETSc版本：

```C
char  version(lengthofversion);
PetscErrorCode PetscGetVersion(char version[], size_t lengthofversion)
```

该函数可在运行时获取PETSc版本信息。