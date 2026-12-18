(development)=

# PETSc 开发环境

在开发 PETSc 的过程中，你可能会发现以下内容有助于设置构建和开发环境。

## 有影响力的 `configure` 标志

- `--with-strict-petscerrorcode`:

  这会使 `PetscErrorCode` 不可丢弃（参见 `PETSC_NODISCARD`），以便捕获遗漏 `PetscCall()` 及类似情况。因此，*强烈鼓励* 你使用此选项进行 `configure`。CI 已经启用了它，在本地这样做可以省去重新运行的麻烦。

  绝大多数情况下（包括 C++ 构造函数和析构函数！），都必须修复被丢弃的 `PetscErrorCode` 警告：将调用包装在适当的 `PetscCall()` 变体中。如果你有意忽略返回码以屏蔽警告，可以按以下方式操作：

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

