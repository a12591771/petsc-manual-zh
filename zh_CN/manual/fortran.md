(ch_fortran)=

# 面向Fortran用户的PETSc

确保您的Fortran文件后缀是.F90，而不是.f或.f90。

## Fortran与MPI

默认情况下，PETSc使用MPI Fortran模块`mpi`。要使用`mpi_f08`，请运行`./configure`并带上`--with-mpi-ftn-module=mpi_f08`。

我们不推荐这样做，但可以编写同时适用于`use mpi`或`use mpi_f08`的Fortran代码。您必须使用`MPIU_XXX`声明MPI对象（例如`MPIU_Comm`，PETSc包含文件将其映射为`integer4`或`type(MPI_XXX)`。此外，您必须使用Fortran预处理器处理`MPIU_Status`声明和条目访问。例如，

```fortran
#if defined(PETSC_USE_MPI_F08)
  MPIU_Status status
#else
  MPIU_Status status(MPI_STATUS_SIZE)
#endif
```

然后

```fortran
#if defined(PETSC_USE_MPI_F08)
      tag = status%MPI_TAG
#else
      tag = status(MPI_TAG)
#endif
```

## 数值常量

由于Fortran编译器不会自动将子程序调用中数值常量参数（整数和实数）的长度更改为预期长度，PETSc提供了指示常量种类的参数。

```fortran
   interface
     subroutine SampleSubroutine(real, complex, integer, MPIinteger)
       PetscReal real         ! real(PETSC_REAL_KIND)
       PetscComplex complex   ! real(PETSC_REAL_KIND) or complex(PETSC_REAL_KIND)
       PetscInt integer       ! integer(PETSC_INT_KIND)
       PetscMPIInt MPIinteger ! integer(PETSC_MPIINT_KIND)
     end subroutine
   end interface
   ...
   ! Fortran () automatically sets the complex KIND to correspond to the KIND of constant arguments
   call SampleSubroutine(real = 1.0_PETSC_REAL_KIND, complex = (0.1_PETSC_REAL_KIND, 0.0_PETSC_REAL_KIND), integer = 1_PETSC_INT_KIND, MPIinteger = 1_PETSC_MPIINT_KIND)
   ! For variable arguments one must set the complex kind explicitly or it defaults to single precision
   PetscReal a = 0.1, b = 0.0
   call SampleSubroutine(real = 1.0_PETSC_REAL_KIND, complex = cmplx(a, b, PETSC_REAL_KIND), integer = 1_PETSC_INT_KIND, MPIinteger = 1_PETSC_MPIINT_KIND)
```

## 基本Fortran API差异

(sec_fortran_includes)=

### 模块与包含文件

您必须同时使用PETSc包含文件和模块。在每个函数和模块定义的开头，您需要类似如下内容

```fortran
#include "petsc/finclude/petscXXX.h"
   use petscXXX
```

PETSc的Fortran包含文件位于目录
`$PETSC_DIR/$PETSC_ARCH/include/petsc/finclude`，模块文件位于`$PETSC_DIR/$PETSC_ARCH/include`

包含文件是嵌套的，也就是说，例如，`petsc/finclude/petscmat.h`自动包含
`petsc/finclude/petscvec.h`等等。模块也是嵌套的。可以使用

```c
use petsc
```

来包含所有模块。

### 声明PETSc对象变量

您可以使用以下任一方式声明PETSc对象变量：

```fortran
XXX variablename
```

```fortran
type(tXXX) variablename
```

例如，

```fortran
#include "petsc/finclude/petscvec.h"
  use petscvec

  Vec b
  type(tVec) x
```

像`PetscInt`和`PetscReal`这样的PETSc类型只是基本Fortran类型的别名，不能写成`type(tPetscInt)`

PETSc对象在声明时总是自动初始化，因此您不需要（也不应该）执行

```fortran
type(tXXX) x = PETSC_NULL_XXX
XXX x = PETSC_NULL_XXX
```

要使变量不再指向先前分配的PETSc对象，请使用例如，

```fortran
   Vec x, y
   PetscInt one = 1
   PetscCallA(VecCreateMPI(PETSC_COMM_WORLD, one, PETSC_DETERMINE, x, ierr))
   y = x
   PetscCallA(VecDestroy(x, ierr))
   PetscObjectNullify(y)
```

否则`y`将是一个悬空指针，访问它会导致崩溃。


### 调用序列

Fortran版本的调用序列在大多数情况下与C版本相同，除了在{any}`sec_fortran_errors`中讨论的错误检查变量。

从Fortran调用PETSc函数时处理参数的关键区别是

- 不能将标量变量传递给期望数组的函数，{any}`sec_passarray`。
- 必须使用类型特定的`PETSC_NULL`参数，例如`PETSC_NULL_INTEGER`、{any}`sec_nullptr`。
- 对于输出数组的参数，必须传递指向数组的指针，例如`PetscScalar, pointer \:\: a(\:)`，
  {any}`sec_fortranarrays`.
- `PETSC_DECIDE`及其相关项需要匹配参数类型，例如`PETSC_DECIDE_INTEGER`。

将浮点数传入PETSc Fortran子程序时，始终确保将它们标记为双精度（例如，传入`10.d0`而不是`10.0`，或将它们声明为PETSc变量，例如
`PetscScalar one = 1.0`）。否则，编译器将输入解释为单
精度数，这可能导致崩溃或其他神秘问题。我们**强烈**建议在每个Fortran子程序开头使用`implicit none`选项并声明所有变量。

(sec_fortran_errors)=

### 错误检查

在Fortran版本中，每个PETSc例程的最后一个参数是整数错误变量。如果检测到错误，错误代码非零；否则为零。例如，`KSPSolve()`的Fortran和C变体分别在下面给出，其中`ierr`表示`PetscErrorCode`错误变量：

```fortran
call KSPSolve(ksp, b, x, ierr) ! Fortran
ierr = KSPSolve(ksp, b, x);    // C
```

为了正确处理错误，不应使用上述语法，而应使用

```fortran
PetscCall(KSPSolve(ksp, b, x, ierr))   ! Fortran subroutines
PetscCallA(KSPSolve(ksp, b, x, ierr))  ! Fortran main program
PetscCall(KSPSolve(ksp, b, x))         // C
```

(sec_passarray)=

### 将数组传递给PETSc函数

许多PETSc函数将数组作为参数；在Fortran中，即使“数组”长度为1，也必须作为数组传递（不同于Fortran 77，其中可以将标量传递给期望数组的函数）。传递单个值时，可以使用Fortran []表示法将标量作为数组传递，例如

```fortran
PetscCall(VecSetValues(v, one, [i], [val], ierr))
```

此技巧只能用于向PETSc例程传递数据的数组，不能用于从PETSc例程接收数据的数组。例如，

```fortran
PetscCall(VecGetValues(v, one, idx, [val], ierr))
```

是无效的，并且不会将`val`设置为正确的值。

(sec_nullptr)=

### 将空指针传递给PETSc函数

许多PETSc C函数可以选择传递`NULL`参数（例如，`MatCreateSeqAIJ()`的第五个参数）。从Fortran中，用户*必须*传递`PETSC_NULL_XXX`来表示空参数（其中`XXX`是`INTEGER`、`DOUBLE`、`CHARACTER`、
`SCALAR`、`VEC`、`MAT`等，取决于参数类型）。例如，当不需要选项前缀时
在例程`PetscOptionsGetInt()`中，必须在Fortran中使用以下命令：

```fortran
PetscCall(PetscOptionsGetInt(PETSC_NULL_OPTIONS, PETSC_NULL_CHARACTER, PETSC_NULL_CHARACTER, '-name', N, flg, ierr))
```

如果代码期望数组，则使用`PETSC_NULL_XXX_ARRAY`。例如：

```fortran
PetscCall(MatCreateSeqDense(comm, m, n, PETSC_NULL_SCALAR_ARRAY, A))
```

当PETSc函数返回多个数组（例如`DMDAGetOwnershipRanges()`）且用户不需要某些数组时，必须传递`PETSC_NULL_XXX_POINTER`作为参数。例如，

```fortran
PetscInt, pointer :: lx(:), ly(:)
PetscCallA(DMDAGetOwnershipRanges(dm, lx, ly, PETSC_NULL_INTEGER_POINTER, ierr))
PetscCallA(DMDARestoreOwnershipRanges(dm, lx, ly, PETSC_NULL_INTEGER_POINTER, ierr))
```

完全定义的Fortran派生类型（C结构体）参数，例如`MatFactorInfo`或`PetscSFNode`，不能从Fortran传递为空。必须为这些参数传入正确定义的变量。

最后，当子程序通过参数返回`PetscObject`时，要检查它是否为`NULL`，必须使用：

```fortran
if (PetscObjectIsNull(dm)) then
if (.not. PetscObjectIsNull(dm)) then
```

你不能使用

```fortran
if (dm .eq. PETSC_NULL_DM) then
```

注意，

```fortran
if (PetscObjectIsNull(PETSC_NULL_VEC)) then
```

对于任何 PETSc 对象，将始终返回 true。

这些使用 `NULL` 类型的特化是必需的，因为 Fortran 的严格类型检查系统以及缺少 `NULL` 的概念，如果传递了错误的 `NULL` 类型，Fortran 编译器通常会警告你。

(sec_fortranarrays)=

### PETSc 函数的输出数组

对于返回 `PetscInt`、`PetscScalar`、`PetscReal` 数组或 PETSc 对象数组的 PETSc 例程参数，传入一个指向数组的指针，PETSc 例程返回一个包含这些值的数组。例如，

```c
PetscScalar *a;
Vec         v;
VecGetArray(v, &a);
```

在 Fortran 中为，

```fortran
PetscScalar, pointer :: a(:)
Vec,         v
VecGetArray(v, a, ierr)
```

对于返回字符串（数组）的 PETSc 例程参数，例如 `const char *str[]`，传入一个足够长以容纳结果的字符串。例如，

```fortran
character*(80)  str
PetscCall(KSPGetType(ksp,str,ierr))
```

结果被复制到 `str` 中。

类似地，对于用户提供一个字符数组（待填充）后跟数组长度的 PETSc 例程，例如 `char name[], size_t nlen`。在 Fortran 中，传入一个足够长以容纳结果的字符串，但不传入单独的长度参数。例如，

```fortran
character*(80)  str
PetscCall(PetscGetHostName(name,ierr))
```

### 矩阵、向量和 IS 索引

无论使用 C 还是 Fortran，PETSc 中的所有矩阵、向量和 `IS` 在 PETSc API 中都使用从零开始的索引。例如，
`MatSetValues()` 和 `VecSetValues()` 始终使用
从零开始的索引。更多细节参见 {any}`sec_matoptions`。

对 Fortran 数组（例如通过 `VecGetArray()` 获得的数组）进行索引时，使用 Fortran 约定，通常从 1 开始，但诸如 `DMDAVecGetArray()` 这样的特殊例程除外，它使用由 `DMDAGetCorners()` 提供的范围。

(sec_fortran_context)=

### 设置例程与上下文

某些 PETSc 函数将用户函数和该函数的上下文作为参数。例如

```fortran
external func
SNESSetFunction(snes, r, func, ctx, ierr)
SNES snes
Vec r
PetscErrorCode ierr
```

其中 `func` 的调用序列为

```fortran
subroutine func(snes, x, f, ctx, ierr)
SNES snes
Vec x,f
PetscErrorCode ierr
```

并且 `ctx` 几乎可以是任何东西（在 C 中表示为 `void *`）。

在 Fortran 中，它必须是一个派生类型，如下所示

```fortran
subroutine func(snes, x, f, ctx, ierr)
SNES snes
Vec x,f
type (AppCtx)   ctx
PetscErrorCode ierr
...

external func
SNESSetFunction(snes, r, func, ctx, ierr)
SNES snes
Vec r
PetscErrorCode ierr
type (AppCtx)   ctx
```

或一个 PETSc 对象

```fortran
subroutine func(snes, x, f, ctx, ierr)
SNES snes
Vec x,f
Vec ctx
PetscErrorCode ierr
...

external func
SNESSetFunction(snes, r, func, ctx, ierr)
SNES snes
Vec r
PetscErrorCode ierr
Vec ctx
```

或什么都不提供

```fortran
subroutine func(snes, x, f, dummy, ierr)
SNES snes
Vec x,f
integer dummy(*)
PetscErrorCode ierr
...

external func
SNESSetFunction(snes, r, func, 0, ierr)
SNES snes
Vec r
PetscErrorCode ierr
```

某些 PETSc 函数在参数中返回上下文，例如 `SNESGetApplicationContext()`。在 C 中，它们作为 `void *` 指针处理，因此可以编写如下代码

```c
AppCtx *ctx;
SNESGetApplicationContext(snes, &ctx);
```

在 Fortran 中，它们必须声明为指针，例如，
```fortran
type(AppCtx), pointer :: ctx
call SNESGetApplicationContext(snes, ctx)
```

但遗憾的是，仅这样做还不够。还必须在接口定义中明确告诉 Fortran 编译器：`SNESGetApplicationContext()` 期望 `ctx` 参数是一个指向 `type(AppCtx)` 的指针，因为 Fortran 禁止指向未知类型的指针。PETSc 提供宏来轻松提供此信息，例如使用，

```fortran
Interface_SNESGetApplicationContext(AppCtx)
end interface
```

必须将这些行插入 Fortran 源代码中插入接口定义的位置，例如参见，
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5f90.F90.html">src/snes/tests/ex590.F90</a>. For those interested,
这些宏的源代码可以在位于 `$PETSC_DIR/$PETSC_ARCH/include/petsc/finclude/*.h` 的生成的 Fortran 包含文件中找到。


当函数指针（在 Fortran 中声明为 external）作为参数传递给 PETSc 函数时，假定该函数引用的是与被调用的 PETSc 接口函数使用相同语言编写的例程。例如，如果
`SNESSetFunction()` 从 C 调用，则该函数必须是 C 函数。同样，如果从 Fortran 调用它，则
该函数必须是用 Fortran 编写的（一个子例程）。

如果你使用的是具有绑定函数（方法）的 Fortran 类，如下所示
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tests/ex18f90.F90.html">src/snes/tests/ex18f90.F90</a>, the context cannot be passed
用于函数指针设置例程，例如 `SNESSetFunction()`。相反，必须使用 `SNESSetFunctionNoInterface()`，并在用户代码中直接定义接口，参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tests/ex18f90.F90.html">ex18f90.F90</a>
以获取完整演示。

(sec_fortcompile)=

### 编译和链接 Fortran 程序

参见 {any}`sec_writing_application_codes`。


(sec_fortran_examples)=

## Fortran 示例程序

下面给出了说明 PETSc Fortran 接口的示例程序，它们分别对应于
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tests/ex19f.F90.html">Vec Test ex19f</a>,
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex4f.F90.html">Vec Tutorial ex4f</a>,
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/classes/draw/tests/ex5f.F90.html">Draw Test ex5f</a>,
和
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex1f.F90.html">SNES Tutorial ex1f</a>,
分别对应。我们还建议 Fortran 程序员参考本手册中列出的 C 示例，因为这两种语言中的 PETSc 用法仅略有不同。

:::{admonition} 清单：`src/vec/vec/tests/ex19f.F90`
:name: vec-test-ex19f

```{literalinclude} /../src/vec/vec/tests/ex19f.F90
:end-at: end
:language: fortran
```
:::

(listing_vec_ex4f)=

:::{admonition} 清单：`src/vec/vec/tutorials/ex4f.F90`
:name: vec-ex4f

```{literalinclude} /../src/vec/vec/tutorials/ex4f.F90
:end-before: '!/*TEST'
:language: fortran
```
:::

:::{admonition} 清单：`src/sys/classes/draw/tests/ex5f.F90`
:name: draw-test-ex5f

```{literalinclude} /../src/sys/classes/draw/tests/ex5f.F90
:end-at: end
:language: fortran
```
:::

:::{admonition} 清单：`src/snes/tutorials/ex1f.F90`
:name: snes-ex1f

```{literalinclude} /../src/snes/tutorials/ex1f.F90
:end-before: '!/*TEST'
:language: fortran
```
:::

### 从 C 调用 Fortran 例程（以及从 Fortran 调用 C 例程）

只有当您计划从 Fortran 调用您 **自己** 的 C 函数，或从 C 调用 Fortran 函数时，这里的信息才适用。不同的编译器对从 C 调用的 Fortran 例程（或从 Fortran 调用的 C 例程）有不同的命名方法。大多数 Fortran 编译器会将 Fortran 例程中的大写字母改为全小写。某些编译器中，Fortran 编译器会在每个 Fortran 例程名末尾附加一个下划线；例如，Fortran 例程 `Dabsc()` 将从 C 中用 `dabsc_()` 调用。其他编译器会将 Fortran 例程名中的所有字母改为大写。

PETSc 提供两个宏（在 C/C++ 中定义），以帮助编写混合 C/C++ 和 Fortran 的可移植代码。它们是 `PETSC_HAVE_FORTRAN_UNDERSCORE` 和 `PETSC_HAVE_FORTRAN_CAPS`，将在文件中定义
`$PETSC_DIR/$PETSC_ARCH/include/petscconf.h`，基于编译器的
约定。这些宏的用法例如如下：

```fortran
#if defined(PETSC_HAVE_FORTRAN_CAPS)
#define dabsc_ DABSC
#elif !defined(PETSC_HAVE_FORTRAN_UNDERSCORE)
#define dabsc_ dabsc
#endif
.....
dabsc_( &n,x,y); /* call the Fortran function */
```
