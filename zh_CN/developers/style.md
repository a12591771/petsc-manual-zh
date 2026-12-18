(style)=

# PETSc 风格与使用指南

PETSc 团队采用某些约定，使源代码保持一致并更易于维护。我们将互换使用术语 *子类*、*实现* 或 *类型* [^footnote-1] 来指代抽象基类的具体实现。例如，`KSPGMRES` 是基类 `KSP` 的一个类型。

## 变量、函数等的名称一致性极为重要。我们使用以下几种约定

变量、函数等名称的一致性极为重要。我们采用若干约定

01. 所有函数名和枚举类型均由缩写词或单词组成，且每个词的首字母大写，例如 `KSPSolve()` 和 `MatGetOrdering()`。

02. 所有枚举元素和宏变量均以全大写字母命名。当它们由多个完整单词组成时，每个单词之间用下划线分隔。例如，`MAT_FINAL_ASSEMBLY`。

03. PETSc 对象（其 `struct` 定义以 `PETSCHEADER` 开头）使用格式 `_p_<petscobjectname>` 命名；`_p_` 前缀专用于这些对象。由 `struct` 定义的其他对象可以使用格式 `_n_<objectname>`，但不严格执行此约定。

04. PETSc 私有的函数（应用程序代码无法调用）要么

    - 带有附加的 `_Private`（例如 `StashValues_Private`）。
    - 带有附加的 `_Subtype`（例如 `MatMult_SeqAIJ`）。

    In addition, functions that are not intended for use outside of a
    particular file are declared `static`. Also, see the item
    on symbol visibility in {ref}`usage_of_petsc_functions_and_macros`.

05. 结构中的函数名（例如 `_matops`）与基础应用程序函数名相同，但不含对象前缀并采用小写形式。例如，`MatMultTranspose()` 的结构名称为 `multtranspose`。

06. 类函数的实现名称应以函数名开头，后接下划线和实现名称，例如 `KSPSolve_GMRES()`。

07. 每个应用程序可用的函数以类对象名开头，随后是任何子类名，例如 `ISInvertPermutation()`、`MatMult()` 或 `KSPGMRESSetRestart()`。

08. PETSc 为用户可提供的函数提供的默认函数以 `Default` 结尾（例如 `PetscSignalHandlerDefault()`）。

09. 选项数据库键使用小写字母，单词之间用下划线分隔，并与该选项关联的函数名一致，但不含“set”或“get”一词，例如 `-ksp_gmres_restart`。

10. 特定 `XXXType` 值（例如 `MATSEQAIJ`）中不含下划线，除非它们引用使用下划线的另一个软件包，例如 `MATSOLVERSUPERLU_DIST`。

11. 函数的 typedef 应以 `Fn` 结尾，例如 `SNESFunctionFn`。

12. 使用短语 `infinity or NaN`，而不是 `NaN or infinity`。

13. 使用缩写 `NaN` 表示 Not-a-Number。

(stylepetsccount)=

## PETSc 与标准数据类型

1. `PetscInt` 通常用于数组索引和数组长度。它是带符号的 32 位或 64 位 `int`，具体取决于 `./configure` 选项 `--with-64-bit-indices`。32 位版本可能存在整数溢出。

2. `PetscCount` 是 `ptrdiff_t`（在 64 位系统上为 64 位），应将其用于数组大小（条目数）以及可能变得很大的索引。应始终使用 `PetscIntCast()` 来完成到 `PetscInt` 的转换（从 `PetscCount` 转换而来）。由于在大多数配置中，`PetscCount` 的数组所需内存是 `PetscInt` 数组的两倍，大多数索引数组（例如 `ISGetIndices()` 使用 `PetscInt`；当这些数组变得过大时，必须使用 `--with-64-bit-indices` 来 `./configure` PETSc）。在大多数情况下，宜使用 `PetscCount` 代替 `PetscInt64`。

3. `size_t` 用于保存内存量的变量，通常以字节为单位。它**不应**用于数组中的条目数或数组索引，这些应使用 `PetscCount` 或 `PetscInt`。尽管 `size_t` 是无符号的，因此其值可以大于可存储在 `PetscCount` 中的值，但这些大小在实践中永远不会达到，因此可以通过 `(PetscCount)` 从 `size_t` 变量强制转换为 `PetscCount` 变量，但**不要**转换为 `PetscInt`。不应盲目地将 `PetscCount` 或 `PetscInt` 转换为 `size_t`，因为当值为负数时，会产生垃圾值。

4. **切勿**盲目插入从可能更长的整数（按位数）到更短整数的强制转换，例如

   ```
   PetscInt64 a
   PetscInt b
   b = (PetscInt)a
   ```

   仅仅是为了避免编译器警告。除非你完全确定该值能放入较少的位数中，否则应使用适当的 PETSc 转换函数。

5. MPI 4.0 支持在新 API 中使用 `MPI_Count`（大计数），供许多以前使用 `int` 的 MPI 函数使用，这些新 API 的 MPI 函数名以 `_c` 结尾。由于并非所有已安装的 MPI 实现都具备此类支持，请使用 `MPIU_XXX()` 例程，这些例程对计数参数使用 `PetscCount`，并在可能时使用大计数 MPI 版本。当无法使用时，它们会先检查输入计数参数的大小；如果这些参数无法放入 MPI 所需的 `int`，则报错；如果可以放入，则自动调用标准 MPI 函数。

   ```
   sizeof(MPI_Count) >= sizeof(PetscCount) >= sizeof(PetscInt)
   sizeof(PetscInt64) >= sizeof(PetscCount) >= sizeof(PetscInt)
   sizeof(MPI_Count) may be strictly greater than sizeof(PetscInt64)
   ```

## 编码约定与风格

在 PETSc 源代码中，我们遵循以下准则，以确保代码统一且易于维护。

### C 语言格式

PETSc 根目录下的 `.clang-format` 文件控制空白字符和基本布局。你可以使用 `make clangformat` 在整个仓库中运行格式化工具。所有合并请求都必须正确格式化；对于合并请求，会使用 `make checkclangformat` 自动检查这一点。

即使使用了 `clang-format`，仍有许多关于代码格式的决策必须不断做出。其中一部分会使用 `make checkbadSource` 对合并请求进行自动检查。

01. 头文件中的函数原型不应包含函数参数名。例如，

    ```
    PETSC_EXTERN PetscErrorCode MyFunction(PetscInt); // Correct
    PETSC_EXTERN PetscErrorCode MyFunction(PetscInt argumentname); // Incorrect
    ```

    However the `typedef` declaration of function types must include the names of the function argument. For example,

    ```
    PETSC_EXTERN_TYPEDEF typedef PetscErrorCode MyFunctionFn(PetscInt); // Incorrect
    PETSC_EXTERN_TYPEDEF typedef PetscErrorCode MyFunctionFn(PetscInt argumentname); // Correct
    ```

02. 特定类型（例如 `PetscInt`）的所有局部变量应尽可能列在同一行；否则应列在相邻行。注意，不同元数（间接层级）的指针被视为不同类型。`clang-format` 会自动处理如下所示的缩进。

    ```
    // Correct
    PetscInt   a, b, c;
    PetscInt  *d, *e;
    PetscInt **f;

    // Incorrect
    PetscInt a, b, c, *d, *e, **f;
    ```

03. 局部变量应尽可能在声明时初始化

    ```
    // Correct
    PetscInt a = 11;

    PetscFunctionBegin;
    // use a

    // Incorrect
    PetscInt a;

    PetscFunctionBegin;
    a = 11;
    // use a
    ```

04. 所有 PETSc 子程序代码块*必须*在局部变量声明之后以一个空行开头，接着是 `PetscFunctionBegin`。

    ```
    // Correct
    PetscInt x;

    PetscFunctionBegin;

    // Incorrect
    PetscInt x;
    PetscFunctionBegin;

    // Incorrect
    PetscInt x;
    y = 11;
    ```

05. PETSc 示例中的函数（包括 `main()`）应将 `PetscFunctionBeginUser` 作为局部变量声明后的第一行。

06. 以 `PetscFunctionBegin` 开头的 PETSc 函数必须始终通过 `PetscFunctionReturn()` 或 `PetscFunctionReturnVoid()` 返回，而不能通过 `return` 返回。如果函数返回 `PetscErrorCode`，则必须始终使用 `PetscFunctionReturn(PETSC_SUCCESS)` 返回。

07. 确实使用 return 的函数应使用 `return xx;` 而非 `return(xx);`

08. 所有 PETSc 函数调用都必须使用 `PetscCall()` 宏检查返回值的错误。应将其包裹在相关函数调用外层。

    ```
    PetscCall(MyFunction(...)); // Correct
    PetscErrorCode ierr = MyFunction(...);PetscCall(ierr); // Incorrect
    ```

    The only exceptions to this rule are begin-end style macros which embed local variables
    or loops as part of their expansion
    (e.g. `PetscOptionsBegin()`/`PetscOptionsEnd()`). These handle errors internally
    and do not need error checking.

    ```
    // Correct
    PetscOptionsBegin(...);
    PetscOptionsEnd();
    ```

    As a rule, always try to wrap the function first; if this fails to compile, you do
    not need to add the error checking.

    Calls to external package functions are generally made with `PetscCallExternal()` or its variants that are specialized for particular packages, for example `PetscCallBLAS()`

09. 单操作 `if` 和 `else` 命令不应包裹在花括号中。应按如下方式处理：

    ```
    if ( ) XXXX;
    else YYY;
    ```

    not

    ```
    if ( ) {XXXX;}
    else {YYY;}
    ```

    When the controlled statement is a `for` or `while` loop, place it on its own line below the `if` or `else`:

    ```
    if ( )
      for ( ; ; ) XXXX;
    else
      while ( ) YYY;
    ```

    `do { ... } while`, `switch`, and a plain single statement (including `else if`) are unaffected and stay on the same line.

    Braces around the `if` or `else` body are acceptable when the controlled statement contains a braced block, such as a loop with a multi-statement body:

    ```
    if ( ) {
      for ( ; ; ) {
        XXXX;
        YYY;
      }
    }
    ```

10. 不要在源文件中留下被注释掉的代码段或由 `ifdef foo` 保护的无用源代码。

11. 使用经典块注释（`/* There must be a space before the first word in the comment and a space at the end */`，
    (`/*Do not do this*/`) for multi-line comments, and `// Comment` for single-line comments in source files.

12. 不要在多行注释的每一行开头或结尾放置 `*`。

13. 不要使用 `/* ---- ... ----- */` 或类似结构来分隔源代码文件的不同部分。

14. 注释中应使用恰当的语法和拼写。

15. 所有变量必须在代码块开头声明（C90 风格），绝不能与代码混在一起。不过，当变量仅在有限作用域内使用时，鼓励在该作用域中声明它们。例如：

    ```
    if (cond) {
      PetscScalar *tmp;

      PetscCall(PetscMalloc1(10, &tmp));
      // use tmp
      PetscCall(PetscFree(tmp));
    }
    ```

    The only exception to this is variables used exclusively within a `for` loop, which must
    be declared inside the loop initializer:

    ```
    // Correct
    for (PetscInt i = 0; i < n; ++i) {
      // loop body
    }
    ```

    ```
    // Correct, variable used outside of loop
    PetscInt i;
    ```

    ```
    for (i = 0; i < n; ++i) {
      // loop body
    }
    j = i;
    ```

    ```
    // Incorrect
    PetscInt i;
    ...
    for (i = 0; i < n; ++i) {
      // loop body
    }
    ```

16. 当有助于提高代码可读性时，开发者可以使用 // 拆分非常长的行。例如：

    ```
    f[j][i].omega = xdot[j][i].omega + uxx + uyy //
                  + (vxp * (u - x[j][i - 1].omega) + vxm * (x[j][i + 1].omega - u)) * hy //
                  + (vyp * (u - x[j - 1][i].omega) + vym * (x[j + 1][i].omega - u)) * hx //
                  - .5 * grashof * (x[j][i + 1].temp - x[j][i - 1].temp) * hy;
    ```

17. 允许在源代码中使用 `// clang-format off`，但仅应在必要时使用。当通过行尾的 // 拆分代码行可行时，不应使用它。

    ```
    // clang-format off
    f ...
    // clang-format on
    ```

18. `size` 和 `rank` 应专用于 `MPI_Comm_size()` 和 `MPI_Comm_rank()` 的结果，除非必要，应避免为这些值使用其他变量名。

19. 不要仅为了保存 `PETSC_COMM_WORLD` 或 `PETSC_COMM_SELF` 而引入 `MPI_Comm` 变量。应在每个调用处直接使用这些常量。只有当通信器可能不同于这些常量时，才适合使用变量（例如，通信器是从某个对象中提取的，或作为参数传入）。

### C 用法

01. 不要使用不属于 C99、C++11 和 MSVC v1900+（Visual Studio 2015）交集的语言特性。此类禁用特性的例子包括变长数组。注意，C++ 不支持变长数组（包括 VLA 指针），且 C11 将其设为可选。可以通过 `PetscDesignatedInitializer()` 宏使用指定初始化器。

02. 数组值不会被修改的数组和指针参数应标记为 `const` 参数。

03. 传递给函数的标量值*绝不能*标记为 `const`。

04. 通常带有 `void **` 参数以返回指向某些数据的指针的子程序，应原型化为 `void *`。这可以避免调用者在每次函数调用中放置 `(void **)` 强制转换。例如参见 `DMDAVecGetArray()`。另见本节第 11 条。

05. 不要使用 `register` 指令。

06. 应显式比较指针和 `PetscBool` 值，而不是依赖隐式真值测试。对于指针，使用 `if (v == NULL)` 或 `if (v != NULL)`，而不是 `if (!v)` 或 `if (v)`。对于 `PetscBool`，使用 `if (flg == PETSC_TRUE)` 或 `if (flg == PETSC_FALSE)`，而不是 `if (flg)` 或 `if (!flg)`。

07. 在 C 和 C++ 代码中，尽可能避免 `#ifdef` 或 `#ifndef`。而应使用 `#if defined` 或 `#if !defined`。更好的是使用 `PetscDefined()`（见下文）。对于头文件保护，使用 `#pragma once`（见 08）。

    Fortran sources and headers use a different rule. Use `#if defined` to test that a
    macro is defined, and `#ifndef` to test that it is not defined. Do not use `#ifdef` or
    `!defined`. To combine a not-defined test with other tests, nest an `#ifndef` block.
    The Fortran dependency scanner of CMake's Makefile generator does not recognize
    `#if !defined` header guards. Before CMake 4.2, the include cycles of the `finclude`
    headers make it hang.

08. C 和 C++ 头文件使用 `#pragma once` 作为头文件保护。它必须是文件中第一个非注释行。头文件中不得有开头或结尾的空（非注释）行。例如，请这样做

    ```
    /*
      It's OK to have

      comments
    */
    // before the guard
    #pragma once

    // OK, other headers included after the guard
    #include <petscdm.h>
    #include <petscdevice.h>

    // OK, other preprocessor symbols defined after the guard
    #define FOO_BAR_BAZ

    // OK, regular symbols defined after the guard
    typedef struct _p_PetscFoo *PetscFoo;
    ...
    ```

    Do not do

    ```
    // ERROR, empty lines at the beginning of the header



    // ERROR, included other headers before the guard
    #include <petscdm.h>
    #include <petscdevice.h>

    // ERROR, defined other preprocessor symbols before the guard
    #define FOO_BAR_BAZ

    // ERROR, defined regular symbols before the guard
    typedef struct _p_PetscFoo *PetscFoo;

    #pragma once
    ```

    Fortran headers that need a guard, such as the `finclude` headers, use `#ifndef` and
    `#define` instead of `#pragma once` (see 07).

09. 切勿在 PETSc 代码或示例中使用诸如 `rand()` 之类的系统随机数生成器，因为这些生成器在不同系统上可能产生不同结果，从而使可移植性测试变得困难。应改用 `PetscRandom`，无论使用何种系统，它都会产生相同结果。

10. PETSc 中可以使用可变参数宏，但必须能在 MSVC v1900+（Visual Studio 2015）下工作。大多数编译器对 `__VA_ARGS__` 的 C99/C++11 规则有符合标准的实现，但 MSVC 的实现不符合标准，可能需要变通方案。有关如何规避 MSVC 的限制以编写在两个环境中都可用的宏的示例，请参见 `PetscDefined()`。

11. 上下文变量声明为 `PetscCtx`，它是 `void *` 的 typedef。当上下文变量作为函数参数返回时，它们声明为 `PetscCtxRt`，它也是 `void *` 的 typedef。另请参见本节第 4 条。例如，参见 `SNESSetApplicationContext()` 和 `SNESGetApplicationContext()`。`PetscCtx` 和 `PetscCtxRt` 用于为接受上下文的函数自动提供 Fortran 绑定。在 Fortran 中，上下文必须是 Fortran 派生类型，`type(xxx)`。

12. 在类函数宏的宏体中，如果周围运算符可能改变某个参数的解析，则给该参数加括号；完整的调用参数不需要加括号。切勿给 `#` 或 `##` 的操作数加括号，也不要给用作类型的参数加括号；参见 `PetscConcat_()` 和 `PetscObjectParameterDeclare()`。

(usage_of_petsc_functions_and_macros)=

### PETSc 函数与宏的用法

01. 较长的条件预处理块应给任何 `#else` 或 `#endif` 指令加上注释，注释中包含（或解释）布尔条件，或者如果第一个指令测试某个宏是否已定义，则包含该宏的名称。读者应能阅读宏块的任意部分并找到或推断出最初的 `#if`。也就是说：

    ```
    #if defined(MY_MACRO)
    // many lines of code
    #else // MY_MACRO (use name of macro)
    // many more lines of code
    #endif // MY_MACRO

    #if MY_MACRO > 10
    // code
    #else // MY_MACRO < 10
    // more code
    #endif // MY_MACRO > 10
    ```

02. 公共 PETSc 包含文件（`petsc*.h`）不应引用私有 PETSc `petsc/private/*impl.h` 包含文件。

03. 公共和私有 PETSc 包含文件不能引用位于 PETSc 源码树中的包含文件。

04. 所有公共函数都必须使用适当的 `PetscValidXXX()` 宏对其参数进行合理性检查。这些检查必须出现在 `PetscFunctionBegin` 和 `PetscFunctionReturn()` 之间。例如

    ```
    PetscErrorCode PetscPublicFunction(Vec v, PetscScalar *array, PetscInt collectiveInt)
    {
      PetscFunctionBegin;
      PetscValidHeaderSpecific(v, VEC_CLASSID, 1);
      PetscAssertPointer(array, 2);
      PetscValidLogicalCollectiveInt(v, collectiveInt, 3);
      ...
      PetscFunctionReturn(PETSC_SUCCESS);
    }
    ```

    See `include/petsc/private/petscimpl.h` and search for "PetscValid" to see all
    available checker macros.

05. 尽可能使用 `PetscDefined()`，而不是预处理条件语句。例如，使用：

    ```
    if (PetscDefined(USE_DEBUG)) { ... }
    ```

    instead of:

    ```
    #if defined(PETSC_USE_DEBUG)
      ...
    #endif
    ```

    The former usage allows syntax and type-checking in all configurations of
    PETSc, whereas the latter needs to be compiled with and without debugging
    to confirm that it compiles.

06. *切勿*在 `return` 语句中放置函数调用；不要写成

    ```
    PetscFunctionReturn( somefunction(...) ); /* Incorrect */
    ```

07. *不要*在 `PetscFunctionBegin;` 之后立即放置空行，也不要在 `PetscFunctionReturn(PETSC_SUCCESS);` 之前立即放置空行。

08. 不要在 PETSc 源代码中包含 `assert.h`。不要使用 `assert()`，它在 MPI 并行环境中表现不佳。可以在适当的地方使用 `PetscAssert()`。请参见 `PetscCall()` 文档，了解何时使用 `PetscCheck()` 而非 `PetscAssert()` 的指导。

09. 错误消息应简短但信息丰富。用户应能从你的错误消息中合理诊断出更大的问题。

10. 除了可能在 PETSc 完全初始化之前被调用的代码外，始终使用 `PetscMallocN()`（例如 `PetscMalloc1()`）、`PetscCallocN()`、`PetscNew()` 和 `PetscFree()`，而不要使用 `malloc()` 和 `free()`。

11. 不属于 2.1 标准的 MPI 例程和宏，在没有适当的 `configure` 检查和 `#if PetscDefined()` 检查时，不应在 PETSc 中使用。还应提供在该 MPI 特性不可用时可以工作的代码；例如，

    ```
    #if PetscDefined(HAVE_MPI_REDUCE_LOCAL)
      PetscCallMPI(MPI_Reduce_local(inbuf, inoutbuf, count, MPIU_INT, MPI_SUM));
    #else
      PetscCallMPI(MPI_Reduce(inbuf, inoutbuf, count, MPIU_INT, MPI_SUM, 0, PETSC_COMM_SELF));
    #endif
    ```

12. 不要引入与现有 MPI 例程功能基本相同的 PETSc 例程。例如，不要编写一个例程 `PetscGlobalSum()`，它接收标量值并对其执行 `MPI_Allreduce()`。而应直接在代码中使用 MPI 例程 `MPI_Allreduce()`。

    For `MPIU_Allreduce()`, prefer `MPI_IN_PLACE` when the receive buffer is
    writable and can be initialized with the local contribution before the
    collective. Do not introduce a separate auxiliary send buffer solely for
    the reduction; retain one when the receive buffer cannot safely hold the
    local contribution.

13. 切勿使用诸如 `PetscInt flops = 0;` 之类的局部变量计数器来累加浮点运算次数，然后再将总数传给 `PetscLogFlops()`。应在发生浮点运算的位置直接使用 `PetscCall(PetscLogFlops(n));`。

14. 旨在供用户直接使用的库符号应在其各自的公共头文件中声明为 `PETSC_EXTERN`。仅供内部使用的符号则应声明为 `PETSC_INTERN`。请注意，对于仅局部于单个翻译单元的符号，这样做是不必要的；这些符号应声明为 `static`。PETSc 可以配置为为每个顶层类（`Mat`、`Vec`、`KSP` 等）构建单独的共享库，并且这些类的插件实现可以作为单独的共享库包含进来；因此，原本私有的符号可能需要标记为 `PETSC_SINGLE_LIBRARY_INTERN`。例如

    - `MatStashCreate_Private()` 被标记为 `PETSC_INTERN`，因为它在编译单元之间使用，但仅在 `Mat` 包内；
    - 所有函数（例如 `KSPCreate()`）若包含在公共头文件（`include/petsc*.h`）中，都应标记为 `PETSC_EXTERN`；
    - `VecLoad_Default()` 被标记为 `PETSC_SINGLE_LIBRARY_INTERN`，因为它可能跨库边界使用，但不打算对用户可见；

15. 在移除或重命名 API 函数、类型或枚举器之前，应在相关头文件中使用 `PETSC_DEPRECATED_XXX()` 来指明新用法以及弃用将首次出现的 PETSc 版本号。旧函数或类型连同弃用警告应至少保留一个主要版本。除非有特定理由，否则我们不会移除对已弃用功能的支持；不会仅仅因为该功能已被弃用“很长时间”就移除它。

    The function or type’s manual page should be updated (see {ref}`manual_page_format`).
    For example,

    ```
    typedef NewType OldType PETSC_DEPRECATED_TYPEDEF("Use NewType (since version 3.9)");

    PETSC_DEPRECATED_FUNCTION("Use NewFunction() (since version 3.9)") PetscErrorCode OldFunction();

    #define OLD_ENUMERATOR_DEPRECATED  OLD_ENUMERATOR PETSC_DEPRECATED_ENUM("Use NEW_ENUMERATOR (since version 3.9)")
    typedef enum {
      OLD_ENUMERATOR_DEPRECATED = 3,
      NEW_ENUMERATOR = 3
    } MyEnum;
    ```

    Note that after compiler preprocessing, the enum above would be transformed into something like

    ```
    typedef enum {
      OLD_ENUMERATOR __attribute__((deprecated)) = 3,
      NEW_ENUMERATOR = 3
    } MyEnum;
    ```

16. 在移除或重命名选项数据库键之前，`PetscOptionsDeprecated()` 应至少使用一个主要版本。除非有特定理由，否则我们不会移除对已弃用功能的支持；不会仅仅因为该功能已被弃用“很长时间”就移除它。

17. PETSc ASCII 输出例程（例如 `PetscPrintf()`）中的格式字符串，对所有类型为 `PetscInt` 的 PETSc 变量都应使用 `%" PetscInt_FMT "`，而不是 `%d`。

18. 传递给 PETSc ASCII 输出例程（例如 `PetscPrintf()`）的所有类型为 `PetscReal` 的参数，都必须强制转换为 `double`，例如：

    ```
    PetscCall(PetscPrintf(PETSC_COMM_WORLD, "Norm %g\n", (double)norm));
    ```

19. 在适当情况下，确保每个 `XXXSetYYY()` 函数都有一个对应的 `XXXGetYYY()` 函数，用于获取所设置的对象或值。

20. 对于临时向用户提供资源或对象的 `XXXGetYYY()` 函数，在适当情况下确保有对应的 `XXXRestoreYYY()` 来归还该资源。例如，参见 `VecGetArray()` 和 `VecRestoreArray()`。请注意，Fortran API 有时有一个恢复 API 函数，而在 C 中不需要。

## GPU 可移植性软件层

由于 CUDA 和 HIP 编程接口在结构上几乎相同（例如 `cudaMalloc()` 和 `hipMalloc()`），PETSc 通过一个称为类 CUDA 编程模型（CUPM）的共享抽象，为两者一次性实现其向量、矩阵和设备管理支持，{cite}`mills2024`。单一模板化代码路径在编译时特化到任一后端，因此功能通常同时到达 CUDA 和 HIP，并在两者之间表现一致。只要任一后端可用，就定义 C 预处理器宏 `PETSC_HAVE_CUPM`。CUPM 是开发者级 API 中的内部实现细节，而不是面向用户的 API。

## 格式化注释

PETSc 使用格式化注释来生成文档（手册页）。文档使用 Sowing 包 {cite}`gropp1993sowing2` 创建，Sowing 及其格式的文档可在 <http://wgropp.cs.illinois.edu/projects/software/sowing/> 找到；特别是，参见 `doctext` 的文档。目前，doctext 生成以 `.md` 结尾的 Markdown 文件，随后由 Sphinx 处理。

- `/*@` 函数的格式化注释。.
- `/*E` 枚举的格式化注释。.
- `/*S` 数据类型（例如 `KSP`）的格式化注释。.
- `/*J` 字符串类型（例如 `KSPType`）的格式化注释。.
- `/*MC` 用于文档的 CPP 宏或枚举值的格式化注释。

开发者手动提供的 Fortran 接口文件放入目录 `ftn-custom`，而自动生成的文件放入 `$PETSC_ARCH/ftn` 目录树中的目录。

每个包含格式化注释的包含文件都需要有一行形式为

> ```
> /* SUBMANSEC = submansec (for example Sys) */
> ```

前后各有一个空行。对于源代码，此信息位于该源代码目录中的 makefile 内，格式为

> ```
> MANSEC   = DM
> SUBMANSEC= DMPlex
> ```

### 包含文件内容

PETSc 为其 API 提供公共包含 C/C++ 文件。PETSc 特定方面的材料通常拆分为两个公共包含文件，名称形式为 `petsc*.h` 和 `petsc*types.h`。例如，`petscsys.h` 和 `petscsystypes.h`。使用两个文件的目的是减少包含文件之间的依赖关系，这可以通过两种方式减少 PETSc 的编译时间：

- 当编译源文件只需要 `petsc*types.h` 信息时，编译器无需花时间处理 `petsc*.h` 中的所有内容。例如，由于包括 `PC`、`KSP`、`SNES`、`TS` 在内的求解器 API 都使用 `DM` 参数，它们的源代码必须包含 `petscdmtypes.h`，但除了极少数源文件外，并不需要 `petscdm.h`。

- 在开发新代码并将新函数 API 添加到现有 `petsc*.h` 时，只有那些明确需要 `petsc*.h` 的源文件会重新编译，使用 `petsc*types.h` 的源文件则不会，从而将五分钟的重新编译缩短为一分钟。同样，这里以求解器 API 和 `DM` 为例。

一般而言，`petsc*types.h` 文件包含非函数指针的 typedef（例如 `typedef struct _p_DM *DM`）、枚举以及非函数式 C 预处理宏（例如 `#define PETSC_DRAW_X "x"`）。函数原型、函数指针 typedef（例如 `SNESFunctionFn`）和函数式 C 预处理宏
（例如 `#define PetscMalloc1()`）位于 `petsc*.h` 中。这些一般规则可能存在出于特定原因的例外。

每个公共头文件 `petsc*.h` 都必须包含其对应的 `petsc*types.h`（如果存在），以确保直接包含该公共头文件时类型定义可用。

包含文件中不应存在循环，也就是说，任何头文件都不应直接或间接地包含自身。应尽量减少某个包含文件必须包含的包含文件数量。

选项数据库和 PETSc 查看器 API 是尽量减少包含关系这一原则的有意例外：由于它们在 PETSc 和应用程序代码中广泛使用，`petscsys.h` 会包含 `petscoptions.h` 和 `petscviewer.h`，以方便每个包含 `petscsys.h` 的文件。为避免产生循环，两个 `#include` 行出现在 `petscsys.h` 的*末尾*，位于其自身所有声明之后；`petscviewer.h` 和 `petscoptions.h` 只依赖基本的 `petsc*types.h` 头文件，绝不依赖 `petscsys.h` 的其余部分，因此到处理它们时，`petscsys.h` 已经完整。

最好不要将静态内联函数放入公共 `petsc*.h` 包含文件中，除非确实出于性能需要，或者用于已弃用的函数。将整个函数放入包含文件可能要求包含多个其他包含文件，而这些文件原本无需在该包含文件中暴露。

(manual_page_format)=

### 手册页格式

公共 API 中的每个函数、typedef、类、宏、枚举等都必须包含以下数据，并正确格式化（参见 codes 部分），以生成完整的手册页以及（可能的）Fortran 接口。下面所有条目都应以空行分隔。除非另有说明，否则在每个节标题后添加一个换行符。

01. 条目名称，后跟一个破折号和简短（一句话）描述。

02. 如果要记录由预处理器宏实现的函数
    (e.g., `PetscOptionsBegin()`), an explicit `Synopsis:` section
    noting the required header and the function signature.

03. 如果要记录函数，则描述该函数的“集合性”。

    - 如果该函数无需在多个（或可能全部）MPI 进程上调用，则为 `Not Collective`。
    - 如果该函数是集合操作，则为 `Collective`。
    - 如果该函数是集合操作但不需要任何实际同步（例如，统一设置类参数），则为 `Logically Collective; yyy must contain a common value`。任何必须在 MPI 通信器所有秩上具有相同值的参数 yyy，都应在此处注明。

04. 如果该函数在 Fortran 中不受支持，则在集合性信息之后，在同一行提供 `; No Fortran support`。

05. 如果要记录带输入参数的函数，则在 `Input Parameter(s):` 节中列出输入参数描述。

06. 如果要记录带输出参数的函数，则在 `Output Parameter(s):` 节中列出输出参数描述。

07. 如果任何输入或输出参数是函数指针，则应按以下风格记录

    ```console
    Calling sequence of `func()`:
    . arg - the integer argument description
    ```

08. 当为与选项数据库交互的函数或对象编写文档时，应在`Options Database Key(s):`节中列出选项数据库键的列表。

    The standard format is

    ```
    -objectname_optionname variablename - text explaining the option
    ```

    When possible `variablename` should match the string used for declaring
    the variable in the manual pages. The default value may be provided at the end
    of the text.

    Optional arguments are indicated with

    ```
    -objectname_optionname [optionalvariablename] - text explaining the option
    ```

    When the option accepts a comma separated list of values this may be indicated
    with

    ```
    -objectname_optionname variablename1,variablename2 - text explaining the option
    ```

    Note there should be no spaces between the commas.

    For options with a small set of possible values one may use, for example,

    ```
    -objectname_optionname (true|false) - text explaining the option
    ```

    Note that in this situation a `variablename` is never provided and there
    should be no spaces around the pipes.

    Three periods may be used to indicate any number of additional possibilities, for example,

    ```
    -objectname_optionname p1,p2,...,pn - text explaining the option
    ```

    Never use etc to indicate more possibilities.

    Examples of a more complex form:

    ```
    -start_in_debugger [(noxterm)],[(gdb|lldb|...)]
    ```

    indicates one may use, for example, `-start_in_debugger`, or `-start_in_debugger noxterm`,
    or `-start_in_debugger gdb`, or `-start_in_debugger noxterm,gdb`.

    ```
    -objects_dump [(all)]
    ```

    indicates one may use either, `-objects_dump` or `-objects_dump all`.

09. `Level:`（无换行），后跟`beginner`、`intermediate`、`advanced`、`developer`或`deprecated`。这应列在各个`Note(s):`节之前。

10. （可选）一个`Note(s):`节，包含深入讨论、技术注意事项、特殊情况等。如果返回的指针/对象是否需要由用户释放/销毁存在歧义，则应在此处提及该信息。

11. （如适用）一个`Fortran Note(s):`节，详细说明从Fortran调用或使用该项的任何相关差异。

12. （如适用）一个`Developer Note(s):`节，详细说明面向开发人员的任何相关代码信息，例如，为什么实现特定算法。

13. （如适用）引用应使用\{cite}\`Bibtex-key\`内联表示，其中Bibtex键位于文件`doc/petsc.bib`中，如`PCFIELDSPLIT`的手册页所示。

14. `.seealso:`（无换行，此文本左侧无空格），后跟相关手册页的列表。这些手册页通常还应在其`.seealso:`节中指回本手册页。这是注释中的最后一项。`.seealso:`项后不应有空行。

15. 手册页中出现的所有PETSc函数（顶部标题中的函数除外）应写为`` `Func()` ``或`` `Func`(args) ``，其中`Func`放在单反引号内，参数（如果有）放在反引号外的括号中。所有PETSc枚举类型和宏等也应括在单反引号内。这包括`.seealso:`行中列出的每一项。

16. 每个新的API条目（如函数和类型定义）必须具有对应的手册页。没有上述手册页，合并请求将无法被接受。

17. 每个新的API条目（如函数和类型定义）必须在`doc/changes/dev.md`文件中列出。没有`doc/changes/dev.md`文件中的上述条目，合并请求将无法被接受。

18. 文档（包括手册页和MarkDown文件）中的数学公式应使用LaTeX记法纳入。方程与包围的$之间不应有空白。在LaTeX表达式中不应使用星号表示乘法。在LaTeX表达式中，应使用`\|`而不是`||`来表示范数。

[^footnote-1]: Type也指子类的字符串名称。

### Makefile格式

1. 行继续符`"\"`的左侧或右侧不应有任何空格

2. 避免在makefile规则中出现双空格。例如`"cat file | tr ..."`而不是`"cat  file   |  tr ..."`

3. `";"`后有一个空格，但其前没有。例如`"make ex1; make ex2"`而不是`"make ex1 ;make ex2"`

### 拼写和大小写

1. 专有名词，包括Unix、Linux、X Windows和Microsoft Windows，应完整书写并大写。这包括所有操作系统。Apple计算机操作系统写作macOS。
2. 公司名称和产品名称应大写。
3. 公司名称和传统上全部大写的术语（例如MATLAB、NVIDIA和CUDA）应全部大写。
4. ARM是一系列处理器设计，而Arm是授权这些设计的公司。
5. Unix不应全部大写。
6. Microsoft Windows应始终写成两个词。也就是说，不应缩写为Windows或MS Win等。
7. CMake应按所示大写。
8. BLAS和LAPACK全部大写书写。
9. Open MPI写成两个词。

## 参考文献

```{bibliography} /petsc.bib
:filter: docname in docnames
```
