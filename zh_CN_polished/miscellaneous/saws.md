# SAWs——科学应用 Web 服务器

SAWs 是一个软件库，通过线程、套接字和锁，允许客户端程序读取服务器端（PETSc）应用程序中的变量，并可按需修改这些变量。

## SAWs 的要求与安装

配置 PETSc 时，只需在 `./configure` 命令的参数中加入 `--download-saws` 即可。

也可以从 `https://gitlab.com/petsc/saws` 获取 SAWs 的最新版本，并通过 `--with-saws-dir=/directorywhereamsisinstalled` 指定其安装目录。

## 在 PETSc 中使用 SAWs

要在浏览器中查看选项，请使用 `-saws_view saws -ts_view_pre saws` 运行 PETSc 应用程序，然后在浏览器中访问 `http://localhost:8080`。如果应用程序运行在另一台机器上，请改为访问该机器的地址。

