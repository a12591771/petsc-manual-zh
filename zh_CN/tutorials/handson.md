(handson)=

# 按数学问题分类的教程

TODO：在此处添加 Python 示例的链接

(handson-example-1)=

## 二维网格上的线性椭圆型偏微分方程

本示例演示的内容：

- 使用命令行选项
- 使用线性求解器
- 处理简单的结构化网格

更多细节：

- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex50.c.html#line1">问题的数学描述</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex50.c.html#line21">源代码</a>

请执行以下操作：

- 编译 `src/ksp/ksp/tutorials/ex50.c`

  ```console
  $ cd petsc/src/ksp/ksp/tutorials
  $ make ex50
  ```

- 在 1 个处理器上运行 3x3 网格示例，并查看组装后的矩阵

  ```console
  $ mpiexec -n 1 ./ex50  -da_grid_x 4 -da_grid_y 4 -mat_view
  ```

  预期输出：

  ```{literalinclude} /../src/ksp/ksp/tutorials/output/ex50_tut_1.out
  :language: none
  ```

- 使用 superlu_dist 在 4 个处理器上运行 120x120 网格，并查看所使用的求解器选项

  ```console
  $ mpiexec -n 4 ./ex50  -da_grid_x 120 -da_grid_y 120 -pc_type lu -pc_factor_mat_solver_type superlu_dist -ksp_monitor -ksp_view
  ```

  预期输出：

  ```{literalinclude} /../src/ksp/ksp/tutorials/output/ex50_tut_2.out
  :language: none
  ```

- 在 4 个处理器上使用多重网格求解器运行 1025x1025 网格，多重网格层级为 9

  ```console
  $ mpiexec -n 4 ./ex50 -da_grid_x 1025 -da_grid_y 1025 -pc_type mg -pc_mg_levels 9 -ksp_monitor
  ```

  预期输出：

  ```{literalinclude} /../src/ksp/ksp/tutorials/output/ex50_tut_3.out
  :language: none
  ```

(handson-example-2)=

## 由随时间变化的一维偏微分方程产生的非线性常微分方程

本示例演示的内容：

- 使用命令行选项
- 处理简单的结构化网格
- 使用 ODE 积分器
- 使用回调函数

更多细节：

- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex2.c.html#line13">问题的数学描述</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex2.c.html#line36">源代码</a>

请执行以下操作：

- 编译 `src/ts/tutorials/ex2.c`

  ```console
  $ cd petsc/src/ts/tutorials
  $ make ex2
  ```

- 在默认网格上使用所有默认求解器选项，在 1 个处理器上运行示例

  ```console
  $ mpiexec -n 1 ./ex2 -ts_max_steps 10 -ts_monitor
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex2_tut_1.out
  :language: none
  ```

- 在 4 个处理器上使用相同选项运行，并监视非线性求解器和线性求解器的收敛性

  ```console
  $ mpiexec -n 4 ./ex2 -ts_max_steps 10 -ts_monitor -snes_monitor -ksp_monitor
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex2_tut_2.out
  :language: none
  ```

- 在 4 个处理器上使用相同选项运行，网格点数为 128

  ```console
  $ mpiexec -n 16 ./ex2 -ts_max_steps 10 -ts_monitor -M 128
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex2_tut_3.out
  :language: none
  ```

(handson-example-3)=

## 结构化网格上的非线性偏微分方程

本示例演示的内容：

- 处理二维结构化网格
- 使用非线性求解器
- 更改默认线性求解器

更多细节：

- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex19.c.html#line19">问题的数学描述</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex19.c.html#line94">主程序源代码</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex19.c.html#line246">物理源代码</a>

请执行以下操作：

- 编译 `src/snes/tutorials/ex19.c`

  ```console
  $ cd petsc/src/snes/tutorials/
  $ make ex19
  ```

- 运行一个使用 4 个处理器、5 层网格细化的示例，监控非线性和线性求解器的收敛情况，并检查所使用的精确求解器

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -snes_monitor -ksp_monitor -snes_view
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_1.out
  :language: none
  ```

- 使用相同选项运行，但将几何多重网格用作线性求解器

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -snes_monitor -ksp_monitor -snes_view -pc_type mg
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_2.out
  :language: none
  ```

  注意，这比默认求解器所需的迭代次数少得多

- 使用相同选项运行，但将代数多重网格（hypre 的 BoomerAMG）用作线性求解器

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -snes_monitor -ksp_monitor -snes_view -pc_type hypre
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_3.out
  :language: none
  ```

  注意，这比默认求解器所需的迭代次数少得多，但比几何多重网格需要更多的线性求解器迭代次数。

- 使用相同选项运行，但使用来自 Trilinos 的 ML 预条件器

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -snes_monitor -ksp_monitor -snes_view -pc_type ml
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_8.out
  :language: none
  ```

- 在1个处理器上使用默认线性求解器运行并分析运行性能

  ```console
  $ mpiexec -n 1 ./ex19 -da_refine 5 -log_view
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_4.out
  :language: none
  ```

  查找以 SNESSolve 开头的行，第四列给出非线性求解的时间。

- 在1个处理器上使用几何多重网格线性求解器运行并分析运行性能

  ```console
  $ mpiexec -n 1 ./ex19 -da_refine 5 -log_view -pc_type mg
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_5.out
  :language: none
  ```

  将 SNESSolve 的运行时间与使用默认求解器的情况进行比较

- 在4个处理器上使用默认线性求解器运行并分析运行性能

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -log_view
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_6.out
  :language: none
  ```

  将 `SNESSolve` 的运行时间与使用默认求解器的1个处理器情况进行比较。加速比是多少？

- 在4个处理器上使用几何多重网格线性求解器运行并分析运行性能

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -log_view -pc_type mg
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_7.out
  :language: none
  ```

  将 SNESSolve 的运行时间与使用多重网格的1个处理器情况进行比较。加速比是多少？为什么多重网格的加速比低于默认求解器的加速比？

(handson-example-4)=

## 非结构化网格上的非线性时变偏微分方程

本示例演示的内容：

- 更改默认 ODE 积分器
- 处理非结构化网格
- 注册您自己的可互换物理和算法模块

更多细节：

- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html">问题的数学描述</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html#line1403">主程序源代码</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html#line186">物理模块的源代码</a>

请执行以下操作：

- 编译 `src/ts/tutorials/ex11.c`

  ```console
  $ cd petsc/src/ts/tutorials
  $ make ex11
  ```

- 在微型混合网格上运行简单平流

  ```console
  $ mpiexec -n 1 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/sevenside.exo
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_1.out
  :language: none
  ```

- 使用 Rosenbrock-W 求解器在小型网格上运行简单平流

  ```console
  $ mpiexec -n 1 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/sevenside.exo -ts_type rosw
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_2.out
  :language: none
  ```

- 在环形区域的较大四边形网格上运行简单平流，采用最小二乘重构且不进行限制，并监测误差

  ```console
  $ mpiexec -n 4 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/annulus-20.exo -monitor Error -advect_sol_type bump -petscfv_type leastsquares -petsclimiter_type sin
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_3.out
  :language: none
  ```

  比较关闭重构后的误差情况。

- 在较大网格上运行浅水问题，采用最小二乘重构和 minmod 限制器，并监测水的高度
  （积分守恒）和能量（不守恒）

  ```console
  $ mpiexec -n 4 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/annulus-20.exo -physics sw -monitor Height,Energy -petscfv_type leastsquares -petsclimiter_type minmod
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_4.out
  :language: none
  ```

