(handson)=

# 按数学问题分类的教程

TODO：在此处添加 Python 示例链接

(handson-example-1)=

## 二维网格上的线性椭圆型偏微分方程

本示例演示：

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

- 在 1 个处理器上运行网格为 3×3 的示例，并查看组装后的矩阵

  ```console
  $ mpiexec -n 1 ./ex50  -da_grid_x 4 -da_grid_y 4 -mat_view
  ```

  预期输出：

  ```{literalinclude} /../src/ksp/ksp/tutorials/output/ex50_tut_1.out
  :language: none
  ```

- 使用 superlu_dist 在 4 个处理器上求解 120x120 网格问题，并查看求解器选项

  ```console
  $ mpiexec -n 4 ./ex50  -da_grid_x 120 -da_grid_y 120 -pc_type lu -pc_factor_mat_solver_type superlu_dist -ksp_monitor -ksp_view
  ```

  预期输出：

  ```{literalinclude} /../src/ksp/ksp/tutorials/output/ex50_tut_2.out
  :language: none
  ```

- 在 4 个处理器上使用多重网格求解器求解 1025x1025 网格问题，并设置 9 个多重网格层级

  ```console
  $ mpiexec -n 4 ./ex50 -da_grid_x 1025 -da_grid_y 1025 -pc_type mg -pc_mg_levels 9 -ksp_monitor
  ```

  预期输出：

  ```{literalinclude} /../src/ksp/ksp/tutorials/output/ex50_tut_3.out
  :language: none
  ```

(handson-example-2)=

## 一维时变偏微分方程导出的非线性常微分方程

本示例演示：

- 使用命令行选项
- 处理简单的结构化网格
- 使用常微分方程积分器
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

- 使用默认网格和默认求解器选项，在 1 个处理器上运行示例

  ```console
  $ mpiexec -n 1 ./ex2 -ts_max_steps 10 -ts_monitor
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex2_tut_1.out
  :language: none
  ```

- 在 4 个处理器上使用相同选项运行，并监视非线性求解器和线性求解器的收敛情况

  ```console
  $ mpiexec -n 4 ./ex2 -ts_max_steps 10 -ts_monitor -snes_monitor -ksp_monitor
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex2_tut_2.out
  :language: none
  ```

- 在 4 个处理器上使用相同选项运行，网格点数设为 128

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
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex19.c.html#line246">物理模型代码</a>

请执行以下操作：

- 编译 `src/snes/tutorials/ex19.c`

  ```console
  $ cd petsc/src/snes/tutorials/
  $ make ex19
  ```

- 使用 4 个处理器运行示例，将网格细化 5 次；监控非线性和线性求解器的收敛情况，并查看实际使用的求解器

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

  注意：与默认求解器相比，这种方法所需的迭代次数少得多。

- 使用相同选项运行，但将代数多重网格（hypre 的 BoomerAMG）用作线性求解器

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -snes_monitor -ksp_monitor -snes_view -pc_type hypre
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_3.out
  :language: none
  ```

  注意：与默认求解器相比，这种方法所需的迭代次数少得多；但与几何多重网格相比，线性求解器的迭代次数更多。

- 使用相同选项运行，但使用来自 Trilinos 的 ML 预条件器

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -snes_monitor -ksp_monitor -snes_view -pc_type ml
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_8.out
  :language: none
  ```

- 使用默认线性求解器，在1个进程上运行程序并查看性能分析结果

  ```console
  $ mpiexec -n 1 ./ex19 -da_refine 5 -log_view
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_4.out
  :language: none
  ```

  查找以 `SNESSolve` 开头的行；第四列给出非线性求解所用的时间。

- 使用几何多重网格线性求解器，在1个进程上运行程序并查看性能分析结果

  ```console
  $ mpiexec -n 1 ./ex19 -da_refine 5 -log_view -pc_type mg
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_5.out
  :language: none
  ```

  将 `SNESSolve` 的运行时间与使用默认求解器时的运行时间进行比较。

- 使用默认线性求解器，在4个进程上运行程序并查看性能分析结果

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -log_view
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_6.out
  :language: none
  ```

  将 `SNESSolve` 的运行时间与使用默认求解器、在 1 个进程上运行的情况进行比较。加速比是多少？

- 在 4 个进程上使用几何多重网格线性求解器运行，并分析运行性能

  ```console
  $ mpiexec -n 4 ./ex19 -da_refine 5 -log_view -pc_type mg
  ```

  预期输出：

  ```{literalinclude} /../src/snes/tutorials/output/ex19_tut_7.out
  :language: none
  ```

  将 `SNESSolve` 的运行时间与使用多重网格、在 1 个进程上运行的情况进行比较。加速比是多少？为什么多重网格的加速比低于默认求解器？

(handson-example-4)=

## 非结构网格上的非线性时变偏微分方程

本示例演示的内容：

- 更换默认 ODE 积分器
- 处理非结构网格
- 注册自定义且可互换的物理模型模块和算法模块

相关资料：

- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html">问题的数学描述</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html#line1403">主程序源代码</a>
- <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html#line186">物理模块的源代码</a>

请完成以下操作：

- 编译 `src/ts/tutorials/ex11.c`

  ```console
  $ cd petsc/src/ts/tutorials
  $ make ex11
  ```

- 在极小型混合网格上运行简单平流

  ```console
  $ mpiexec -n 1 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/sevenside.exo
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_1.out
  :language: none
  ```

- 使用 Rosenbrock-W 求解器，在小型网格上运行简单平流

  ```console
  $ mpiexec -n 1 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/sevenside.exo -ts_type rosw
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_2.out
  :language: none
  ```

- 在环形区域的较大四边形网格上运行简单平流，采用最小二乘重构且不启用限制器，同时监测误差

  ```console
  $ mpiexec -n 4 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/annulus-20.exo -monitor Error -advect_sol_type bump -petscfv_type leastsquares -petsclimiter_type sin
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_3.out
  :language: none
  ```

  比较开启重构与关闭重构时的误差。

- 在较大的网格上运行浅水问题，采用最小二乘重构和 minmod 限制器，并监测水位（积分守恒）和能量（不守恒）

  ```console
  $ mpiexec -n 4 ./ex11 -f ${PETSC_DIR}/share/petsc/datafiles/meshes/annulus-20.exo -physics sw -monitor Height,Energy -petscfv_type leastsquares -petsclimiter_type minmod
  ```

  预期输出：

  ```{literalinclude} /../src/ts/tutorials/output/ex11_tut_4.out
  :language: none
  ```

