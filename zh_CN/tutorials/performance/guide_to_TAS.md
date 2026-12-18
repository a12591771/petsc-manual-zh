# 时间、精度、速度分析（TAS）

```{highlight} none
```

下面是使用 ex13 运行 TAS 的指南，ex13 是一个二维和三维有限元泊松问题：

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

3. 现在当前目录中应存在名为 `ex_13_test.csv` 的日志文件。

4. 使用 `petsc_tas_analysis.py` 分析 CSV 日志。Python 环境必须安装 NumPy、pandas 和 Matplotlib：

   ```
   python3 "$PETSC_DIR/lib/petsc/bin/petsc_tas_analysis.py" -f ex_13_test.csv
   ```

5. 您应在终端窗口中看到类似以下内容：

> ```{literalinclude} exampleTASOutPut.txt
> ```

6. 除非已通过 `defaultGraphs` 在 `configureTAS.py` 中设置了其他输出目录，否则这些图会写入当前目录。

有关使用 TAS 的更详细帮助：：1. 参见详细用户指南
  2. 在命令行中使用 `python3 "$PETSC_DIR/lib/petsc/bin/petsc_tas_analysis.py" -h`

