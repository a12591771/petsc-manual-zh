# SAWs - 科学应用 Web 服务器

SAWs 是一个软件库，它使用线程、套接字和锁，使客户端程序能够读取（并在需要时修改）服务器（PETSc）应用程序中的变量。

## SAWs 的要求与安装

配置 PETSc 时，只需将 `--download-saws` 添加到 `./configure` 的参数中即可。

或者，可以从 `https://gitlab.com/petsc/saws` 获取当前版本的 SAWs，并添加标志 `--with-saws-dir=/directorywhereamsisinstalled`。

## 从 PETSc 使用

要在浏览器中查看选项，请使用 `-saws_view saws -ts_view_pre saws` 运行 PETSc 应用程序，并将浏览器指向 `http://localhost:8080`；或者，如果您的应用程序运行在其他机器上，请将该机器的名称传给浏览器。

