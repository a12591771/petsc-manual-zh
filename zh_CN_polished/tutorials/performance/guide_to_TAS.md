# 时间、精度与速度分析（TAS）

```{highlight} none
```

下面介绍如何使用 ex13 运行 TAS。ex13 示例使用有限元法求解二维和三维泊松问题：

1. 编译 `ex13.c`

> 1. 本示例源文件及对应的 `makefile` 位于 `PETSC_DIR/src/snes/tutorials/`
>
> 2. 使用以下命令编译：
>
> > ```console
> > $ make ex13
> > ```

2. 使用以下命令运行 ex13：

   ```
   mpiexec -n 2 ./ex13 -log_view :ex_13_test.csv:ascii_csv \
     -dm_distribute \
     -dm_plex_box_faces 8,8 \
     -potential_petscspace_degree 1 \
     -snes_convergence_estimate \
     -convest_num_refine 5
   ```

3. 运行后，当前目录中应会生成名为 `ex_13_test.csv` 的日志文件。

4. 使用 `petsc_tas_analysis.py` 分析 CSV 日志。Python 环境必须安装 NumPy、pandas 和 Matplotlib：

   ```
   python3 "$PETSC_DIR/lib/petsc/bin/petsc_tas_analysis.py" -f ex_13_test.csv
   ```

5. 终端中应会显示类似以下内容：

> ```{literalinclude} exampleTASOutPut.txt
> ```

6. 生成的图默认写入当前目录。若要指定其他输出目录，请在 `configureTAS.py` 中设置 `defaultGraphs`。

如需了解 TAS 的详细用法，请参阅：

1. 详细用户指南
2. 在命令行中运行 `python3 "$PETSC_DIR/lib/petsc/bin/petsc_tas_analysis.py" -h`

