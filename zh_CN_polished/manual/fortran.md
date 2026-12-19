(ch_fortran)=

# 面向 Fortran 用户的 PETSc

Fortran 源文件的扩展名应为 `.F90`，不要使用 `.f` 或 `.f90`。

## Fortran与MPI

默认情况下，PETSc 使用 MPI Fortran 模块 `mpi`。若要使用 `mpi_f08`，请在运行 `./configure` 时指定 `--with-mpi-ftn-module=mpi_f08`。

虽然我们不推荐这种做法，但也可以编写同时兼容 `use mpi` 和 `use mpi_f08` 的 Fortran 代码。声明 MPI 对象时必须使用 `MPIU_XXX`，例如 `MPIU_Comm`。PETSc 的包含文件会将其映射为 `integer4` 或 `type(MPI_XXX)`。此外，还必须使用 Fortran 预处理器处理 `MPIU_Status` 的声明以及对其条目的访问。例如：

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

Fortran 编译器不会在子程序调用时自动调整数值常量参数（整数和实数）的 kind，使其符合预期的 kind。因此，PETSc 提供了用于指定常量 kind 的参数。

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

## Fortran API 的基本差异

(sec_fortran_includes)=

### 模块与包含文件

必须同时使用 PETSc 的包含文件和模块。在每个函数或模块定义的开头，都需要添加类似下面的语句：

```fortran
#include "petsc/finclude/petscXXX.h"
   use petscXXX
```

PETSc 的 Fortran 包含文件位于目录
`$PETSC_DIR/$PETSC_ARCH/include/petsc/finclude`，模块文件位于目录 `$PETSC_DIR/$PETSC_ARCH/include`。

包含文件采用嵌套方式。例如，`petsc/finclude/petscmat.h` 会自动包含
`petsc/finclude/petscvec.h` 等文件。模块也采用嵌套方式。可以使用

```c
use petsc
```

一次引入所有模块。

### 声明PETSc对象变量

声明 PETSc 对象变量时，可以使用以下任一形式：

```fortran
XXX variablename
```

```fortran
type(tXXX) variablename
```

例如：

```fortran
#include "petsc/finclude/petscvec.h"
  use petscvec

  Vec b
  type(tVec) x
```

像 `PetscInt` 和 `PetscReal` 这样的 PETSc 类型只是基本 Fortran 类型的别名，不能写成 `type(tPetscInt)`。

PETSc 对象变量在声明时会自动初始化，因此无需（也不应）执行以下操作：

```fortran
type(tXXX) x = PETSC_NULL_XXX
XXX x = PETSC_NULL_XXX
```

若要让变量不再指向之前赋给它的 PETSc 对象，可以按以下示例操作：

```fortran
   Vec x, y
   PetscInt one = 1
   PetscCallA(VecCreateMPI(PETSC_COMM_WORLD, one, PETSC_DETERMINE, x, ierr))
   y = x
   PetscCallA(VecDestroy(x, ierr))
   PetscObjectNullify(y)
```

否则，`y` 将成为悬空指针，访问它会导致程序崩溃。


### 调用序列

Fortran 版本的调用序列在大多数情况下与 C 版本相同，区别在于 Fortran 还需要错误检查变量，详见 {any}`sec_fortran_errors`。

从 Fortran 调用 PETSc 函数时，参数处理上的主要区别如下：

- 不能将标量变量传递给要求数组的函数，详见 {any}`sec_passarray`。
- 必须使用类型匹配的 `PETSC_NULL` 参数，例如 `PETSC_NULL_INTEGER`，详见 {any}`sec_nullptr`。
- 对于输出数组的参数，必须传递数组指针，例如 `PetscScalar, pointer \:\: a(\:)`，详见 {any}`sec_fortranarrays`。
- `PETSC_DECIDE` 等常量的类型必须与参数类型匹配，例如使用 `PETSC_DECIDE_INTEGER`。

向 PETSc Fortran 子程序传递浮点数时，务必确保数值为双精度。例如，应传入 `10.d0`，而不是 `10.0`；也可以将变量声明为 PETSc 类型，例如 `PetscScalar one = 1.0`。否则，编译器会将输入解释为单精度数，可能导致程序崩溃或其他难以诊断的问题。我们**强烈**建议在每个 Fortran 子程序的开头使用 `implicit none`，并声明所有变量。

(sec_fortran_errors)=

### 错误检查

在Fortran中，每个PETSc例程都以一个整数错误变量作为最后一个参数。检测到错误时，错误代码为非零；否则为零。下面分别给出`KSPSolve()`的Fortran和C调用形式，其中`ierr`是`PetscErrorCode`类型的错误变量：

```fortran
call KSPSolve(ksp, b, x, ierr) ! Fortran
ierr = KSPSolve(ksp, b, x);    // C
```

要正确处理错误，应使用以下语法，而不是上面的写法：

```fortran
PetscCall(KSPSolve(ksp, b, x, ierr))   ! Fortran subroutines
PetscCallA(KSPSolve(ksp, b, x, ierr))  ! Fortran main program
PetscCall(KSPSolve(ksp, b, x))         // C
```

(sec_passarray)=

### 向PETSc函数传递数组

许多PETSc函数都以数组作为参数。在Fortran中，即使数组长度为1，也必须将其作为数组传递；这与Fortran 77不同，后者允许将标量传给要求数组的函数。传递单个值时，可以使用Fortran的`[]`表示法将标量构造成数组，例如：

```fortran
PetscCall(VecSetValues(v, one, [i], [val], ierr))
```

这种写法仅适用于向PETSc例程传递数据的数组，不适用于接收PETSc例程输出的数组。例如：

```fortran
PetscCall(VecGetValues(v, one, idx, [val], ierr))
```

这种写法无效，也无法将`val`设为正确的值。

(sec_nullptr)=

### 向PETSc函数传递空指针

许多 PETSc C 函数允许将参数设为 `NULL`（例如 `MatCreateSeqAIJ()` 的第五个参数）。在 Fortran 中，必须使用 `PETSC_NULL_XXX` 表示空参数（其中 `XXX` 根据参数类型取 `INTEGER`、`DOUBLE`、`CHARACTER`、`SCALAR`、`VEC`、`MAT` 等）。例如，调用 `PetscOptionsGetInt()` 时，如果不需要指定选项前缀，必须在 Fortran 中这样写：

```fortran
PetscCall(PetscOptionsGetInt(PETSC_NULL_OPTIONS, PETSC_NULL_CHARACTER, PETSC_NULL_CHARACTER, '-name', N, flg, ierr))
```

如果参数应为数组，则使用 `PETSC_NULL_XXX_ARRAY`。例如：

```fortran
PetscCall(MatCreateSeqDense(comm, m, n, PETSC_NULL_SCALAR_ARRAY, A))
```

如果 PETSc 函数返回多个数组（例如 `DMDAGetOwnershipRanges()`），而用户不需要其中某些数组，就必须将相应参数设为 `PETSC_NULL_XXX_POINTER`。例如：

```fortran
PetscInt, pointer :: lx(:), ly(:)
PetscCallA(DMDAGetOwnershipRanges(dm, lx, ly, PETSC_NULL_INTEGER_POINTER, ierr))
PetscCallA(DMDARestoreOwnershipRanges(dm, lx, ly, PETSC_NULL_INTEGER_POINTER, ierr))
```

对于 `MatFactorInfo` 或 `PetscSFNode` 这类完整定义的 Fortran 派生类型（对应 C 结构体），不能传递空值；必须为相应参数传入一个正确定义的变量。

最后，如果子程序通过参数返回 `PetscObject`，要检查它是否为 `NULL`，必须使用：

```fortran
if (PetscObjectIsNull(dm)) then
if (.not. PetscObjectIsNull(dm)) then
```

不能使用：

```fortran
if (dm .eq. PETSC_NULL_DM) then
```

注意，

```fortran
if (PetscObjectIsNull(PETSC_NULL_VEC)) then
```

无论传入哪种 PETSc 对象，此调用都会返回 `true`。

之所以需要这些 `NULL` 类型特化，是因为 Fortran 的类型检查十分严格，而且没有 `NULL` 的概念。传入错误类型的 `NULL` 时，Fortran 编译器通常会发出警告。

(sec_fortranarrays)=

### PETSc 例程的输出数组

对于返回 `PetscInt`、`PetscScalar`、`PetscReal` 数组或 PETSc 对象数组的 PETSc 例程，需要传入一个数组指针；例程会通过该指针返回包含相应值的数组。例如，

```c
PetscScalar *a;
Vec         v;
VecGetArray(v, &a);
```

对应的 Fortran 写法是：

```fortran
PetscScalar, pointer :: a(:)
Vec,         v
VecGetArray(v, a, ierr)
```

对于返回字符字符串（数组）的 PETSc 例程参数，例如 `const char *str[]`，应传入一个长度足以容纳结果的字符串。例如，

```fortran
character*(80)  str
PetscCall(KSPGetType(ksp,str,ierr))
```

结果被复制到 `str` 中。

类似地，对于要求用户传入字符数组（用于填充）及其长度的 PETSc 例程，例如 `char name[], size_t nlen`，在 Fortran 中应传入一个长度足以容纳结果的字符串，而不必传入单独的长度参数。例如，

```fortran
character*(80)  str
PetscCall(PetscGetHostName(name,ierr))
```

### 矩阵、向量和 IS 索引

无论使用 C 还是 Fortran，PETSc API 中的所有矩阵、向量和 `IS` 都采用从零开始的索引。例如，
`MatSetValues()` 和 `VecSetValues()` 始终使用
从零开始的索引。更多详情参见 {any}`sec_matoptions`。

对 Fortran 数组（例如通过 `VecGetArray()` 获得的数组）进行索引时，通常遵循 Fortran 约定，从 1 开始。例外情况包括 `DMDAVecGetArray()`：它使用 `DMDAGetCorners()` 返回的范围作为索引范围。

(sec_fortran_context)=

### 设置例程与上下文

某些 PETSc 函数接受用户函数及其上下文作为参数。例如：

```fortran
external func
SNESSetFunction(snes, r, func, ctx, ierr)
SNES snes
Vec r
PetscErrorCode ierr
```

`func` 的调用形式如下：

```fortran
subroutine func(snes, x, f, ctx, ierr)
SNES snes
Vec x,f
PetscErrorCode ierr
```

`ctx` 几乎可以是任何类型的对象（在 C 中表示为 `void *`）。

在 Fortran 中，`ctx` 必须是派生类型，例如：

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

也可以是一个 PETSc 对象。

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

或不提供上下文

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

某些 PETSc 函数会通过参数返回上下文，例如 `SNESGetApplicationContext()`。在 C 中，上下文作为 `void *` 指针处理，因此可以这样编写：

```c
AppCtx *ctx;
SNESGetApplicationContext(snes, &ctx);
```

在 Fortran 中，必须将上下文声明为指针，例如：
```fortran
type(AppCtx), pointer :: ctx
call SNESGetApplicationContext(snes, ctx)
```

但仅这样做还不够。还必须在接口定义中明确告知 Fortran 编译器，`SNESGetApplicationContext()` 的 `ctx` 参数是指向 `type(AppCtx)` 的指针，因为 Fortran 不允许指向未知类型的指针。PETSc 提供了宏，可方便地声明这一信息，例如：

```fortran
Interface_SNESGetApplicationContext(AppCtx)
end interface
```

必须将这些行放在 Fortran 源代码中定义接口的位置。示例见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5f90.F90.html">src/snes/tests/ex590.F90</a>。感兴趣的读者可以在生成的 Fortran 包含文件中查看这些宏的源代码；文件位于 `$PETSC_DIR/$PETSC_ARCH/include/petsc/finclude/*.h`。


将函数指针（在 Fortran 中声明为 `external`）作为参数传给 PETSc 函数时，PETSc 假定该函数与所调用的 PETSc 接口函数使用相同的语言编写。例如，从 C 调用 `SNESSetFunction()` 时，传入的函数必须是 C 函数；从 Fortran 调用时，传入的函数必须是 Fortran 子程序。

如果使用带有绑定函数（方法）的 Fortran 类，例如
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tests/ex18f90.F90.html">src/snes/tests/ex18f90.F90</a>，就不能将上下文传给 `SNESSetFunction()` 这类用于设置函数指针的例程。此时必须改用 `SNESSetFunctionNoInterface()`，并在用户代码中直接定义接口。完整示例见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tests/ex18f90.F90.html">ex18f90.F90</a>。

(sec_fortcompile)=

### 编译和链接 Fortran 程序

参见 {any}`sec_writing_application_codes`。


(sec_fortran_examples)=

## Fortran 示例程序

以下示例展示了 PETSc Fortran 接口的用法，分别对应
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tests/ex19f.F90.html">Vec Test ex19f</a>、
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex4f.F90.html">Vec Tutorial ex4f</a>、
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/classes/draw/tests/ex5f.F90.html">Draw Test ex5f</a>
和
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex1f.F90.html">SNES Tutorial ex1f</a>。
我们也建议 Fortran 程序员参考本手册中的 C 示例，因为 PETSc 在这两种语言中的用法只有少许差异。

:::{admonition} 代码清单：`src/vec/vec/tests/ex19f.F90`
:name: vec-test-ex19f

```{literalinclude} /../src/vec/vec/tests/ex19f.F90
:end-at: end
:language: fortran
```
:::

(listing_vec_ex4f)=

:::{admonition} 代码清单：`src/vec/vec/tutorials/ex4f.F90`
:name: vec-ex4f

```{literalinclude} /../src/vec/vec/tutorials/ex4f.F90
:end-before: '!/*TEST'
:language: fortran
```
:::

:::{admonition} 代码清单：`src/sys/classes/draw/tests/ex5f.F90`
:name: draw-test-ex5f

```{literalinclude} /../src/sys/classes/draw/tests/ex5f.F90
:end-at: end
:language: fortran
```
:::

:::{admonition} 代码清单：`src/snes/tutorials/ex1f.F90`
:name: snes-ex1f

```{literalinclude} /../src/snes/tutorials/ex1f.F90
:end-before: '!/*TEST'
:language: fortran
```
:::

### 从 C 调用 Fortran 例程（以及从 Fortran 调用 C 例程）

只有在您需要从 Fortran 调用自己编写的 C 函数，或从 C 调用自己编写的 Fortran 函数时，才需要了解这里的信息。不同编译器对跨语言调用的例程采用不同的命名规则。大多数 Fortran 编译器会将 Fortran 例程名中的字母转为小写；有些编译器还会在例程名末尾加上下划线。例如，Fortran 例程 `Dabsc()` 在 C 中的名称可能是 `dabsc_()`。另一些编译器则会将例程名中的所有字母转为大写。

PETSc 提供了两个宏（在 C/C++ 中定义），用于编写可移植的 C/C++ 与 Fortran 混合代码：`PETSC_HAVE_FORTRAN_UNDERSCORE` 和 `PETSC_HAVE_FORTRAN_CAPS`。PETSc 会根据编译器的命名规则，在文件 `$PETSC_DIR/$PETSC_ARCH/include/petscconf.h` 中定义相应的宏。用法示例如下：

```fortran
#if defined(PETSC_HAVE_FORTRAN_CAPS)
#define dabsc_ DABSC
#elif !defined(PETSC_HAVE_FORTRAN_UNDERSCORE)
#define dabsc_ dabsc
#endif
.....
dabsc_( &n,x,y); /* call the Fortran function */
```
