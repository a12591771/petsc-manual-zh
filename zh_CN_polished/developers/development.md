(development)=

# PETSc 开发环境

在开发 PETSc 时，以下内容或许有助于你设置构建和开发环境。

## 重要的 `configure` 选项

- `--with-strict-petscerrorcode`:

  此选项会使 `PetscErrorCode` 不可被忽略（参见 `PETSC_NODISCARD`），从而帮助发现遗漏 `PetscCall()` 或类似宏的情况。因此，*强烈建议* 使用此选项运行 `configure`。CI 已启用此选项；你在本地也启用它，就能避免因 CI 报错而重新运行构建。

  在绝大多数情况下（包括 C++ 构造函数和析构函数！），都必须修复丢弃 `PetscErrorCode` 导致的警告：使用适当的 `PetscCall()` 变体包装函数调用。如果你有意忽略返回码以屏蔽警告，可以按以下方式处理：

  ```
  PetscErrorCode ierr;

  ierr = SomePetscFunction(); // OK, capturing result
  (void)ierr; // to silence set-but-not-used warnings
  ```

## 编辑器集成

### Emacs

TODO

### Vim

TODO

