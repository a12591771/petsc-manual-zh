(ch_versionchecking)=

# 检查PETSc版本

PETSc版本在`$PETSC_DIR/include/petscversion.h`中通过三个宏定义
`PETSC_VERSION_MAJOR`、`PETSC_VERSION_MINOR`和`PETSC_VERSION_SUBMINOR`。

shell命令`make getversion`或`$PETSC_DIR/lib/petsc/bin/petscversion`打印PETSc版本。该命令

```console
$ $PETSC_DIR/lib/petsc/bin/petscversion <eq,gt,lt,ge,le> major.minor<.subminor>
```

允许向make文件、CMake文件、configure脚本等添加测试，以确保PETSc版本与您的应用程序兼容。例如，

> ```console
> $ $PETSC_DIR/lib/petsc/bin/petscversion eq 3.22
> ```

如果PETSc版本为3.22（允许任何次版本号），则返回1。而

```console
$ $PETSC_DIR/lib/petsc/bin/petscversion ge 3.21
```

如果PETSc版本为3.21或更高，则返回1。

尽管我们尽量避免更改PETSc API，但这些更改不可避免；因此我们提供工具来帮助管理应用程序，使其对此类更改具有鲁棒性。

## 在configure/make时

该命令

```console
$ $PETSC_DIR/lib/petsc/bin/petscversion eq xxx.yyy[.zzz]
```

如果PETSc版本匹配`xxx.yyy[.zzz]`则打印1，否则打印0。该命令对`lt`、`le`、`gt`和`ge`的工作方式类似。这允许您的应用程序configure脚本，或`makefile`或`CMake`文件，甚至在开始编译代码之前检查PETSc版本是否与应用程序兼容。

## 在编译时

CPP宏

- `PETSC_VERSION_EQ(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_LT(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_LE(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_GT(MAJOR,MINOR,SUBMINOR)`
- `PETSC_VERSION_GE(MAJOR,MINOR,SUBMINOR)`

可在源代码中使用，以根据PETSc版本选择不同的代码路径或报错退出。

## 在运行时

该命令

```C
char  version(lengthofversion);
PetscErrorCode PetscGetVersion(char version[], size_t lengthofversion)
```

提供在运行时访问版本的方式。
