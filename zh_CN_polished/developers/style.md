(style)=

# PETSc 风格与用法指南

PETSc 团队采用了一系列约定，以保持源代码风格一致并便于维护。我们会交替使用 *子类*、*实现* 或 *类型* [^footnote-1] 来指代抽象基类的一种具体实现。例如，`KSPGMRES` 是基类 `KSP` 的一种类型。

## 名称

变量、函数等名称保持一致极为重要。我们采用以下几种约定：

01. 函数名和枚举类型名由缩写或单词组成，各部分均以大写字母开头，例如 `KSPSolve()` 和 `MatGetOrdering()`。

02. 枚举元素和宏变量均使用全大写字母命名。若名称包含多个完整单词，则在单词之间用下划线分隔。例如，`MAT_FINAL_ASSEMBLY`。

03. PETSc 对象的 `struct` 定义以 `PETSCHEADER` 开头，名称格式为 `_p_<petscobjectname>`；`_p_` 前缀专用于这类对象。其他由 `struct` 定义的对象也可以采用 `_n_<objectname>` 格式，但这并非强制约定。

04. PETSc 内部使用、应用程序代码无法调用的函数，要么

    - 在函数名后添加 `_Private`（例如 `StashValues_Private`），
    - 在函数名后添加 `_Subtype`（例如 `MatMult_SeqAIJ`）。

    此外，不打算在特定文件之外使用的函数应声明为 `static`。另请参阅 {ref}`usage_of_petsc_functions_and_macros` 中关于符号可见性的说明。

05. 结构体中的函数名（例如 `_matops`）由对应的应用程序函数名去掉对象前缀并全部改为小写构成。例如，`MatMultTranspose()` 在结构体中的名称为 `multtranspose`。

06. 类函数的实现名应由函数名、下划线和实现名称组成，例如 `KSPSolve_GMRES()`。

07. 应用程序可调用的函数名以类对象名开头，后接子类名（如有），例如 `ISInvertPermutation()`、`MatMult()` 或 `KSPGMRESSetRestart()`。

08. PETSc 为可由用户提供实现的函数提供默认实现；这类函数名以 `Default` 结尾（例如 `PetscSignalHandlerDefault()`）。

09. 选项数据库键使用小写字母，单词之间用下划线分隔，并与该选项关联的函数名一致，但不含“set”或“get”一词，例如 `-ksp_gmres_restart`。

10. 特定的 `XXXType` 值（例如 `MATSEQAIJ`）中不使用下划线；如果名称指向的其他软件包使用下划线，则例外，例如 `MATSOLVERSUPERLU_DIST`。

11. 函数的 typedef 应以 `Fn` 结尾，例如 `SNESFunctionFn`。

12. 使用短语 `infinity or NaN`，而不是 `NaN or infinity`。

13. 使用缩写 `NaN` 表示 Not-a-Number。

(stylepetsccount)=

## PETSc 与标准数据类型

1. `PetscInt` 通常用于数组索引和数组长度。它是带符号的 32 位或 64 位 `int`，具体取决于 `./configure` 选项 `--with-64-bit-indices`。32 位版本可能存在整数溢出。

2. `PetscCount` 是 `ptrdiff_t`（在 64 位系统上为 64 位），应当用于数组大小（条目数）以及可能变得很大的索引。从 `PetscCount` 转换为 `PetscInt` 时，必须使用 `PetscIntCast()`。在大多数配置中，`PetscCount` 数组所占的内存是 `PetscInt` 数组的两倍，因此大多数索引数组（例如 `ISGetIndices()` 返回的数组）使用 `PetscInt`。如果这些数组可能变得过大，就必须在配置 PETSc 时使用 `--with-64-bit-indices`。在大多数情况下，使用 `PetscCount` 比使用 `PetscInt64` 更合适。

3. `size_t` 用于存储内存量的变量，通常以字节为单位。它**不应**用于表示数组的条目数或数组索引；这些应使用 `PetscCount` 或 `PetscInt`。虽然 `size_t` 是无符号类型，能够表示大于 `PetscCount` 可表示范围的值，但实际中不会遇到这么大的值。因此，可以使用 `(PetscCount)` 将 `size_t` 变量转换为 `PetscCount` 变量，但**不能**转换为 `PetscInt`。不要盲目地将 `PetscCount` 或 `PetscInt` 转换为 `size_t`：如果原值为负数，转换结果将毫无意义。

4. **切勿**盲目插入从可能更长的整数（按位数）到更短整数的强制转换，例如

   ```
   PetscInt64 a
   PetscInt b
   b = (PetscInt)a
   ```

   不能仅仅为了消除编译器警告而进行此类转换。除非完全确定该值能用较少的位数表示，否则应使用适当的 PETSc 转换函数。

5. MPI 4.0 为许多原先使用 `int` 的 MPI 函数提供了大计数新 API，这些 API 使用 `MPI_Count`，函数名以 `_c` 结尾。由于并非所有已安装的 MPI 实现都支持这些 API，请使用计数参数类型为 `PetscCount` 的 `MPIU_XXX()` 例程。这些例程会在可能时调用大计数 MPI 版本；否则，它们会先检查输入计数是否能用 MPI 要求的 `int` 表示。若不能表示，则报错；若能表示，则自动调用标准 MPI 函数。

   ```
   sizeof(MPI_Count) >= sizeof(PetscCount) >= sizeof(PetscInt)
   sizeof(PetscInt64) >= sizeof(PetscCount) >= sizeof(PetscInt)
   sizeof(MPI_Count) may be strictly greater than sizeof(PetscInt64)
   ```

## 编码规范与风格

在 PETSc 源代码中，我们遵循以下准则，以确保代码统一且易于维护。

### C 语言格式

PETSc 根目录下的 `.clang-format` 文件用于控制空白字符和基本代码布局。运行 `make clangformat` 可格式化整个仓库。所有合并请求中的代码都必须符合格式要求；PETSc 会通过 `make checkclangformat` 自动检查。

即使使用了 `clang-format`，代码格式仍有许多方面需要人工判断。合并请求还会通过 `make checkbadSource` 自动检查其中一部分。

01. 头文件中的函数原型不应包含函数参数名。例如，

    ```
    PETSC_EXTERN PetscErrorCode MyFunction(PetscInt); // Correct
    PETSC_EXTERN PetscErrorCode MyFunction(PetscInt argumentname); // Incorrect
    ```

    不过，函数类型的 `typedef` 声明必须包含函数参数名。例如，

    ```
    PETSC_EXTERN_TYPEDEF typedef PetscErrorCode MyFunctionFn(PetscInt); // Incorrect
    PETSC_EXTERN_TYPEDEF typedef PetscErrorCode MyFunctionFn(PetscInt argumentname); // Correct
    ```

02. 特定类型（例如 `PetscInt`）的所有局部变量应尽可能列在同一行；如果无法做到，则应列在相邻行。注意，间接层数不同的指针被视为不同类型。`clang-format` 会自动处理如下所示的缩进。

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

04. 所有 PETSc 子程序的代码块中，局部变量声明之后*必须*留出一个空行，再写 `PetscFunctionBegin`。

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

05. PETSc 示例中的函数（包括 `main()`）应在局部变量声明之后，首先写 `PetscFunctionBeginUser`。

06. 以 `PetscFunctionBegin` 开头的 PETSc 函数必须始终通过 `PetscFunctionReturn()` 或 `PetscFunctionReturnVoid()` 返回，不能使用 `return`。如果函数的返回类型为 `PetscErrorCode`，则必须通过 `PetscFunctionReturn(PETSC_SUCCESS)` 返回。

07. 使用 `return` 的函数应写作 `return xx;`，而不是 `return(xx);`。

08. 所有 PETSc 函数调用都必须使用 `PetscCall()` 宏检查错误。应将宏包裹在相应的函数调用外层。

    ```
    PetscCall(MyFunction(...)); // Correct
    PetscErrorCode ierr = MyFunction(...);PetscCall(ierr); // Incorrect
    ```

    唯一的例外是展开时会包含局部变量或循环的 begin-end 风格宏（例如 `PetscOptionsBegin()`/`PetscOptionsEnd()`）。这类宏会自行处理错误，无需额外检查。

    ```
    // Correct
    PetscOptionsBegin(...);
    PetscOptionsEnd();
    ```

    通常应先尝试用 `PetscCall()` 包裹函数调用；如果这样无法通过编译，就不必添加错误检查。

    调用外部软件包的函数时，通常使用 `PetscCallExternal()`，或针对特定软件包的专用变体，例如 `PetscCallBLAS()`。

09. 对于只执行一个操作的 `if` 和 `else` 分支，不应使用花括号，应按以下方式书写：

    ```
    if ( ) XXXX;
    else YYY;
    ```

    而不要这样：

    ```
    if ( ) {XXXX;}
    else {YYY;}
    ```

    如果 `if` 或 `else` 控制的是 `for` 或 `while` 循环，应将循环另起一行：

    ```
    if ( )
      for ( ; ; ) XXXX;
    else
      while ( ) YYY;
    ```

    `do { ... } while`、`switch` 和普通的单条语句（包括 `else if`）不受此规则影响，仍可与 `if` 或 `else` 写在同一行。

    如果受控语句本身包含带花括号的代码块（例如循环体包含多条语句），则 `if` 或 `else` 的主体可以使用花括号：

    ```
    if ( ) {
      for ( ; ; ) {
        XXXX;
        YYY;
      }
    }
    ```

10. 不要在源文件中留下被注释掉的代码段，也不要用 `ifdef foo` 保护无用代码。

11. 源文件中的多行注释使用经典块注释格式（`/* There must be a space before the first word in the comment and a space at the end */`；不要写成 `/*Do not do this*/`），单行注释使用 `// Comment`。

12. 多行注释的每行开头或结尾都不要加 `*`。

13. 不要使用 `/* ---- ... ----- */` 或类似形式分隔源文件中的代码段。

14. 注释应使用规范的语法和拼写。

15. 所有变量都必须在代码块开头声明（遵循 C90 风格），不能与其他代码混写。不过，如果变量只在有限的作用域内使用，建议在该作用域中声明。例如：

    ```
    if (cond) {
      PetscScalar *tmp;

      PetscCall(PetscMalloc1(10, &tmp));
      // use tmp
      PetscCall(PetscFree(tmp));
    }
    ```

    唯一的例外是仅在 `for` 循环中使用的变量；这类变量必须在循环初始化部分声明：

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

16. 如果有助于提高代码可读性，开发者可以用 `//` 拆分过长的代码行。例如：

    ```
    f[j][i].omega = xdot[j][i].omega + uxx + uyy //
                  + (vxp * (u - x[j][i - 1].omega) + vxm * (x[j][i + 1].omega - u)) * hy //
                  + (vyp * (u - x[j - 1][i].omega) + vym * (x[j + 1][i].omega - u)) * hx //
                  - .5 * grashof * (x[j][i + 1].temp - x[j][i - 1].temp) * hy;
    ```

17. 可以在源代码中使用 `// clang-format off`，但仅限必要时使用。如果通过在行尾添加 `//` 来拆分代码行即可达到目的，就不应使用它。

    ```
    // clang-format off
    f ...
    // clang-format on
    ```

18. `size` 和 `rank` 应仅用于分别表示 `MPI_Comm_size()` 和 `MPI_Comm_rank()` 的结果。除非确有必要，不要用其他变量名表示这些结果。

19. 不要仅为保存 `PETSC_COMM_WORLD` 或 `PETSC_COMM_SELF` 而声明 `MPI_Comm` 变量；应在每个调用处直接使用这些常量。只有通信器可能不同于这两个常量时，才应使用变量（例如，通信器从某个对象中提取，或作为参数传入）。

### C 用法

01. 不要使用不同时兼容 C99、C++11 和 MSVC v1900+（Visual Studio 2015）的语言特性。变长数组就是这类禁用特性的一个例子。请注意，C++ 不支持变长数组（包括 VLA 指针），而 C11 将变长数组列为可选特性。可以通过 `PetscDesignatedInitializer()` 宏使用指定初始化器。

02. 如果数组或指针参数所指向的值不会被修改，应将该参数声明为 `const`。

03. 传递给函数的标量值*绝不能*标记为 `const`。

04. 通常需要通过 `void **` 参数返回数据指针的子程序，应将其函数原型声明为返回 `void *`。这样，调用者就不必在每次调用时都添加 `(void **)` 强制转换。例如，参见 `DMDAVecGetArray()`。另见本节第 11 条。

05. 不要使用 `register` 关键字。

06. 应显式比较指针和 `PetscBool` 值，而不是依赖隐式真值测试。对于指针，使用 `if (v == NULL)` 或 `if (v != NULL)`，而不是 `if (!v)` 或 `if (v)`。对于 `PetscBool`，使用 `if (flg == PETSC_TRUE)` 或 `if (flg == PETSC_FALSE)`，而不是 `if (flg)` 或 `if (!flg)`。

07. 在 C 和 C++ 代码中，尽可能避免 `#ifdef` 或 `#ifndef`。而应使用 `#if defined` 或 `#if !defined`。更好的是使用 `PetscDefined()`（见下文）。对于头文件保护，使用 `#pragma once`（见 08）。

    Fortran 源文件和头文件遵循不同的规则。测试宏已定义时，使用 `#if defined`；测试宏未定义时，使用 `#ifndef`。不要使用 `#ifdef` 或 `!defined`。若要将“未定义”测试与其他测试组合，应嵌套使用 `#ifndef` 块。CMake 的 Makefile 生成器中的 Fortran 依赖项扫描器无法识别 `#if !defined` 形式的头文件保护。在 CMake 4.2 之前，`finclude` 头文件之间的循环包含会导致扫描器挂起。

08. C 和 C++ 头文件使用 `#pragma once` 作为头文件保护指令。它必须是文件中第一条非注释行，且头文件开头和结尾都不能有空行（注释行除外）。例如：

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

    不要这样做：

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

    需要头文件保护的 Fortran 头文件（例如 `finclude` 目录中的头文件）应使用 `#ifndef` 和
    `#define`，而不是 `#pragma once`（参见 07）。

09. 不要在 PETSc 代码或示例中使用 `rand()` 等系统随机数生成器，因为它们在不同系统上可能产生不同结果，给可移植性测试带来困难。应改用 `PetscRandom`；它在不同系统上都能产生相同的结果。

10. PETSc 中可以使用可变参数宏，但宏必须兼容 MSVC v1900+（Visual Studio 2015）。大多数编译器都符合 C99/C++11 对 `__VA_ARGS__` 的规定，但 MSVC 的实现不符合标准，因此可能需要采用变通方案。有关如何绕过 MSVC 的限制，编写同时适用于两种环境的宏，请参见 `PetscDefined()`。

11. 上下文变量声明为 `PetscCtx`，它是 `void *` 的 typedef。作为函数参数返回的上下文变量声明为 `PetscCtxRt`，它同样是 `void *` 的 typedef。另请参见本节第 4 条，例如 `SNESSetApplicationContext()` 和 `SNESGetApplicationContext()`。`PetscCtx` 和 `PetscCtxRt` 用于自动为接受上下文的函数提供 Fortran 绑定。在 Fortran 中，上下文必须是 Fortran 派生类型 `type(xxx)`。

12. 在类函数宏的宏体中，如果外围运算符可能改变参数的解析方式，就应给该参数加括号；完整的函数调用参数无需加括号。切勿给 `#` 或 `##` 的操作数加括号，也不要给用作类型的参数加括号；参见 `PetscConcat_()` 和 `PetscObjectParameterDeclare()`。

(usage_of_petsc_functions_and_macros)=

### PETSc 函数与宏的用法

01. 对于较长的条件预处理块，应在 `#else` 和 `#endif` 指令后添加注释，注明或解释布尔条件；如果首个指令用于测试某个宏是否已定义，则注释中应注明该宏的名称。读者应能从宏块的任意位置找到或推断出最初的 `#if` 条件。例如：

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

02. 公共 PETSc 头文件（`petsc*.h`）不应引用 PETSc 私有头文件 `petsc/private/*impl.h`。

03. PETSc 公共和私有头文件都不能引用 PETSc 源码树中的头文件。

04. 所有公共函数都必须使用适当的 `PetscValidXXX()` 宏检查参数的有效性。这些检查必须放在 `PetscFunctionBegin` 与 `PetscFunctionReturn()` 之间。例如：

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

    查看 `include/petsc/private/petscimpl.h`，搜索 "PetscValid"，即可找到所有可用的检查宏。

05. 尽可能使用 `PetscDefined()`，而不要使用预处理器条件。例如，使用：

    ```
    if (PetscDefined(USE_DEBUG)) { ... }
    ```

    而不要使用：

    ```
    #if defined(PETSC_USE_DEBUG)
      ...
    #endif
    ```

    前一种写法可在 PETSc 的所有配置下进行语法和类型检查；后一种写法则需要分别在启用和未启用调试功能的配置下编译，才能确认代码均可通过编译。

06. *切勿*在 `return` 语句中调用函数。不要写成：

    ```
    PetscFunctionReturn( somefunction(...) ); /* Incorrect */
    ```

07. `PetscFunctionBegin;` 后不要紧接空行；`PetscFunctionReturn(PETSC_SUCCESS);` 前也不要紧邻空行。

08. 不要在 PETSc 源代码中包含 `assert.h`，也不要使用 `assert()`；它不适用于 MPI 并行环境。必要时可以使用 `PetscAssert()`。关于何时使用 `PetscCheck()`、何时使用 `PetscAssert()`，请参阅 `PetscCall()` 文档。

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

    对于 `MPIU_Allreduce()`，如果接收缓冲区可写，且能在集体操作前用本地贡献初始化，应优先使用 `MPI_IN_PLACE`。不要仅为执行归约而另设辅助发送缓冲区；只有接收缓冲区无法安全存放本地贡献时，才保留单独的发送缓冲区。

13. 切勿使用诸如 `PetscInt flops = 0;` 之类的局部变量计数器来累加浮点运算次数，然后再将总数传给 `PetscLogFlops()`。应在发生浮点运算的位置直接使用 `PetscCall(PetscLogFlops(n));`。

14. 旨在供用户直接使用的库符号，应在各自的公共头文件中声明为 `PETSC_EXTERN`；仅供内部使用的符号则应声明为 `PETSC_INTERN`。如果符号仅在单个翻译单元内使用，则无需使用这些声明，应将其声明为 `static`。PETSc 可以配置为按顶层类（`Mat`、`Vec`、`KSP` 等）分别构建共享库，而这些类的插件实现也可以构建为独立共享库。因此，某些原本私有的符号可能需要标记为 `PETSC_SINGLE_LIBRARY_INTERN`。例如：

    - `MatStashCreate_Private()` 被标记为 `PETSC_INTERN`，因为它在编译单元之间使用，但仅在 `Mat` 包内；
    - 所有函数（例如 `KSPCreate()`）若包含在公共头文件（`include/petsc*.h`）中，都应标记为 `PETSC_EXTERN`；
    - `VecLoad_Default()` 被标记为 `PETSC_SINGLE_LIBRARY_INTERN`，因为它可能跨库边界使用，但不打算对用户可见；

15. 在移除或重命名 API 函数、类型或枚举器之前，应在相关头文件中使用 `PETSC_DEPRECATED_XXX()` 来指明新用法以及弃用将首次出现的 PETSc 版本号。旧函数或类型连同弃用警告应至少保留一个主要版本。除非有特定理由，否则我们不会移除对已弃用功能的支持；不会仅仅因为该功能已被弃用“很长时间”就移除它。

    应更新该函数或类型的手册页（参见 {ref}`manual_page_format`）。例如：

    ```
    typedef NewType OldType PETSC_DEPRECATED_TYPEDEF("Use NewType (since version 3.9)");

    PETSC_DEPRECATED_FUNCTION("Use NewFunction() (since version 3.9)") PetscErrorCode OldFunction();

    #define OLD_ENUMERATOR_DEPRECATED  OLD_ENUMERATOR PETSC_DEPRECATED_ENUM("Use NEW_ENUMERATOR (since version 3.9)")
    typedef enum {
      OLD_ENUMERATOR_DEPRECATED = 3,
      NEW_ENUMERATOR = 3
    } MyEnum;
    ```

    请注意，经过编译器预处理后，上述枚举定义会转换为类似下面的形式

    ```
    typedef enum {
      OLD_ENUMERATOR __attribute__((deprecated)) = 3,
      NEW_ENUMERATOR = 3
    } MyEnum;
    ```

16. 移除或重命名选项数据库键之前，必须至少提前一个主要版本调用 `PetscOptionsDeprecated()` 将其标记为弃用。除非有特殊理由，否则不会移除对已弃用功能的支持；不会仅仅因为某项功能已弃用很久就将其移除。

17. 在 PETSc ASCII 输出例程（例如 `PetscPrintf()`）的格式字符串中，所有类型为 `PetscInt` 的 PETSc 变量都应使用 `%" PetscInt_FMT "`，而不是 `%d`。

18. 传递给 PETSc ASCII 输出例程（例如 `PetscPrintf()`）的所有 `PetscReal` 类型参数，都必须转换为 `double`。例如：

    ```
    PetscCall(PetscPrintf(PETSC_COMM_WORLD, "Norm %g\n", (double)norm));
    ```

19. 在适当情况下，确保每个 `XXXSetYYY()` 函数都有对应的 `XXXGetYYY()` 函数，用于获取所设置的对象或值。

20. 对于临时向用户提供资源或对象的 `XXXGetYYY()` 函数，在适当情况下应确保有对应的 `XXXRestoreYYY()` 函数，用于归还该资源。例如，参见 `VecGetArray()` 和 `VecRestoreArray()`。请注意，Fortran API 有时提供了在 C API 中不需要的 restore 函数。

## GPU 可移植性软件层

由于 CUDA 和 HIP 编程接口的结构几乎相同（例如 `cudaMalloc()` 和 `hipMalloc()`），PETSc 通过称为类 CUDA 编程模型（CUPM）的共享抽象，为这两个后端统一实现向量、矩阵和设备管理支持，{cite}`mills2024`。同一条模板代码路径会在编译时特化为相应的后端，因此通常能同时为 CUDA 和 HIP 提供功能，并确保两者的行为一致。只要 CUDA 或 HIP 后端至少有一个可用，就会定义 C 预处理器宏 `PETSC_HAVE_CUPM`。CUPM 是开发者级 API 的内部实现细节，不属于面向用户的 API。

## 格式化注释

PETSc 使用格式化注释生成文档（手册页）。文档由 Sowing 软件包 {cite}`gropp1993sowing2` 生成。Sowing 及其格式的相关文档可参见 <http://wgropp.cs.illinois.edu/projects/software/sowing/>，尤其是 `doctext` 的文档。目前，doctext 会生成扩展名为 `.md` 的 Markdown 文件，之后由 Sphinx 处理。

- `/*@`
  函数的格式化注释。
  .
- `/*E`
  枚举的格式化注释。
  .
- `/*S`
  数据类型（例如 `KSP`）的格式化注释。
  .
- `/*J`
  字符串类型（例如 `KSPType`）的格式化注释。
  .
- `/*MC`
  用于生成文档的 CPP 宏或枚举值的格式化注释。

开发者手动提供的 Fortran 接口文件放在 `ftn-custom` 目录中；自动生成的文件则放在 `$PETSC_ARCH/ftn` 目录树中。

每个包含格式化注释的头文件，都需要在注释前后各留一个空行，并添加如下形式的一行：

> ```
> /* SUBMANSEC = submansec (for example Sys) */
> ```

前后各有一个空行。对于源代码，此信息位于该源代码目录中的 makefile 内，格式为

> ```
> MANSEC   = DM
> SUBMANSEC= DMPlex
> ```

### 头文件内容

PETSc 为其 API 提供公共 C/C++ 头文件。针对 PETSc 的某一方面，相关内容通常分布在两个公共头文件中，文件名分别采用 `petsc*.h` 和 `petsc*types.h` 的形式。例如，`petscsys.h` 和 `petscsystypes.h`。这样拆分是为了减少头文件之间的依赖关系，从而通过以下两种方式缩短 PETSc 的编译时间：

- 如果编译某个源文件只需使用 `petsc*types.h` 中的信息，编译器就不必花时间处理 `petsc*.h` 中的全部内容。例如，`PC`、`KSP`、`SNES` 和 `TS` 等求解器 API 都使用 `DM` 参数，因此其源文件必须包含 `petscdmtypes.h`；但除极少数源文件外，无需包含 `petscdm.h`。

- 开发新代码并向现有 `petsc*.h` 添加函数 API 时，只有确实需要 `petsc*.h` 的源文件会重新编译；只使用 `petsc*types.h` 的源文件不受影响。这样，重新编译可能只需一分钟，而不是五分钟。求解器 API 和 `DM` 也是这一做法的例子。

一般来说，`petsc*types.h` 文件包含非函数指针类型定义（例如 `typedef struct _p_DM *DM`）、枚举，以及非函数式的 C 预处理宏（例如 `#define PETSC_DRAW_X "x"`）。函数原型、函数指针类型定义（例如 `SNESFunctionFn`）和函数式 C 预处理宏（例如 `#define PetscMalloc1()`）则放在 `petsc*.h` 中。出于特定原因，也可能有例外。

每个公共头文件 `petsc*.h` 都必须包含对应的 `petsc*types.h`（如果存在），确保直接包含该公共头文件时，所需的类型定义也可用。

头文件之间不得形成循环依赖，也就是说，任何头文件都不得直接或间接地包含自身。应尽量减少每个头文件所需包含的其他头文件数量。

选项数据库和 PETSc 查看器 API 是减少头文件依赖这一原则的有意例外：由于它们在 PETSc 和应用程序代码中被广泛使用，`petscsys.h` 会包含 `petscoptions.h` 和 `petscviewer.h`，方便所有包含 `petscsys.h` 的文件使用。为避免形成循环依赖，这两条 `#include` 指令放在 `petscsys.h` 的*末尾*，即该文件自身所有声明之后。`petscviewer.h` 和 `petscoptions.h` 只依赖基本的 `petsc*types.h` 头文件，不依赖 `petscsys.h` 的其他内容，因此处理这两个头文件时，`petscsys.h` 的内容已经完整。

除非确有性能需要，或涉及已弃用的函数，否则最好不要在公共 `petsc*.h` 头文件中定义静态内联函数。将整个函数定义放入头文件，可能需要同时包含多个其他头文件，而这些头文件原本不必通过该头文件暴露。

(manual_page_format)=

### 手册页格式

公共 API 中的每个函数、typedef、类、宏、枚举等，都必须包含以下信息，并按规定格式编写（参见 codes 部分），以生成完整的手册页和（可能需要的）Fortran 接口。以下各项之间均应空一行。除非另有说明，否则节标题后应换行。

01. 条目名称，后跟一个破折号和简短（一句话）描述。

02. 如果记录的是由预处理器宏实现的函数（例如 `PetscOptionsBegin()`），则应提供明确的 `Synopsis:` 节，注明所需的头文件和函数签名。

03. 如果要记录函数，则描述该函数的“集合性”。

    - `Not Collective`：该函数无需在多个（或可能是全部）MPI 进程上调用。
    - `Collective`：该函数是集合操作。
    - `Logically Collective; yyy must contain a common value`：该函数在逻辑上是集合操作，但不要求实际同步（例如，统一设置类参数）。应在此处注明所有 MPI 通信器中的进程都必须取相同值的参数 yyy。

04. 如果该函数在 Fortran 中不受支持，则在集合性信息之后，在同一行提供 `; No Fortran support`。

05. 如果要记录带输入参数的函数，则在 `Input Parameter(s):` 节中列出输入参数描述。

06. 如果要记录带输出参数的函数，则在 `Output Parameter(s):` 节中列出输出参数描述。

07. 如果任何输入或输出参数是函数指针，则应按以下风格记录

    ```console
    Calling sequence of `func()`:
    . arg - the integer argument description
    ```

08. 对于与选项数据库交互的函数或对象，应在 `Options Database Key(s):` 节中列出相应的选项数据库键。

    标准格式如下：

    ```
    -objectname_optionname variablename - text explaining the option
    ```

    尽可能让 `variablename` 与手册页中用于声明该变量的字符串一致。可在说明末尾注明默认值。

    可选参数的格式如下：

    ```
    -objectname_optionname [optionalvariablename] - text explaining the option
    ```

    如果选项接受以逗号分隔的值列表，可按以下格式表示：

    ```
    -objectname_optionname variablename1,variablename2 - text explaining the option
    ```

    注意，逗号前后不能有空格。

    对于可选值较少的选项，例如可以使用以下格式：

    ```
    -objectname_optionname (true|false) - text explaining the option
    ```

    注意，这种情况下不应提供 `variablename`，且竖线两侧不能有空格。

    可用三个句点表示还可有任意多个其他选项值，例如：

    ```
    -objectname_optionname p1,p2,...,pn - text explaining the option
    ```

    不要使用 etc 表示还有其他可能值。

    更复杂形式的示例如下：

    ```
    -start_in_debugger [(noxterm)],[(gdb|lldb|...)]
    ```

    表示可以使用例如 `-start_in_debugger`、`-start_in_debugger noxterm`、
    `-start_in_debugger gdb` 或 `-start_in_debugger noxterm,gdb`。

    ```
    -objects_dump [(all)]
    ```

    表示可以使用 `-objects_dump` 或 `-objects_dump all`。

09. `Level:`（后面不换行），随后填写`beginner`、`intermediate`、`advanced`、`developer`或`deprecated`之一。此项应列在所有`Note(s):`节之前。

10. （可选）设置`Note(s):`节，详细说明相关背景、技术注意事项和特殊情况等。如果返回的指针或对象是否需要由用户释放或销毁存在歧义，应在此节说明。

11. （如适用）设置`Fortran Note(s):`节，说明从 Fortran 调用或使用该项时的相关差异。

12. （如适用）设置`Developer Note(s):`节，说明与代码相关的开发者信息，例如采用特定算法的原因。

13. （如适用）在正文中使用\{cite}\`Bibtex-key\`标注参考文献，其中`Bibtex-key`对应文件`doc/petsc.bib`中的条目。示例可参见`PCFIELDSPLIT`的手册页。

14. `.seealso:`（此文本前不换行、不加空格）后列出相关手册页。这些手册页通常也应在各自的`.seealso:`节中链接回当前手册页。此项必须是注释的最后一项；`.seealso:`列表之后不得留空行。

15. 手册页中出现的所有 PETSc 函数（顶部标题中的函数除外）都应写成`` `Func()` ``或`` `Func`(args) ``：将`Func`置于单反引号内，参数（如有）置于反引号外的括号中。所有 PETSc 枚举类型、宏等也都应置于单反引号内，包括`.seealso:`行中的每一项。

16. 每个新增的 API 条目（如函数和类型定义）都必须有对应的手册页，否则合并请求不能获批。

17. 每个新增的 API 条目（如函数和类型定义）都必须列入`doc/changes/dev.md`，否则合并请求不能获批。

18. 文档中的数学公式（包括手册页和 Markdown 文件中的公式）应使用 LaTeX 语法。公式与定界符 `$` 之间不得有空格。在 LaTeX 表达式中，乘法不得用星号表示；表示范数时，应使用 `\|`，而不是 `||`。

[^footnote-1]: Type 也指子类的字符串名称。

### Makefile 格式

1. 行续接符 `"\"` 左右不得有空格。

2. Makefile 规则中应避免连续空格。例如，应写作 `"cat file | tr ..."`，而不是 `"cat  file   |  tr ..."`。

3. 分号 `";"` 前不加空格，后加一个空格。例如，应写作 `"make ex1; make ex2"`，而不是 `"make ex1 ;make ex2"`。

### 拼写与大小写

1. 专有名称应完整拼写，并使用正确的大小写形式，包括 Unix、Linux、X Windows 和 Microsoft Windows；所有操作系统名称均遵循此规则。Apple 的计算机操作系统写作 macOS。
2. 公司名称和产品名称应使用正确的大小写形式。
3. 对于传统上全部使用大写字母的公司名称和术语（例如 MATLAB、NVIDIA 和 CUDA），应全部使用大写字母。
4. ARM 指一系列处理器设计；Arm 指授权这些设计的公司。
5. Unix 不应全部写成大写字母。
6. Microsoft Windows 始终应写作两个词，不得缩写为 Windows、MS Win 等形式。
7. CMake 的大小写应按此形式书写。
8. BLAS 和 LAPACK 均应全部使用大写字母。
9. Open MPI 应写作两个词。

## 参考文献

```{bibliography} /petsc.bib
:filter: docname in docnames
```
