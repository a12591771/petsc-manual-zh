(mr_fork)=

# 检出合并请求的派生分支

开发者有时需要检出并构建合并请求派生分支中的更改。可以使用以下任一方法：

- 检出分支 HEAD 对应的 `COMMIT-SHA`。该 SHA 可在合并请求网页的“Commits”选项卡中找到。

  ```console
  $ git fetch origin <COMMIT-SHA>
  $ git checkout FETCH_HEAD
  ```

- 使用仓库 `URL` 检出分支。合并请求网页上“Source branch”链接的地址包含 `URL` 和 `branchname`。

  ```console
  $ git fetch <URL> <branchname>
  $ git checkout FETCH_HEAD
  ```

- 配置本地 Git 克隆，通过 `MR-NUMBER` 访问合并请求分支。在 `.git/config` 中添加以下内容：

  ```console
  [remote "origin"]
        url = https://gitlab.com/petsc/petsc.git
        pushurl = git@gitlab.com:petsc/petsc.git
        fetch = +refs/heads/*:refs/remotes/origin/*
        fetch = +refs/merge-requests/*:refs/remotes/origin/merge-requests/*
  ```

  现在即可检出该分支：

  ```console
  $ git fetch
  $ git checkout origin/merge-requests/<MR-NUMBER>/head
  ```

# 提交更改并推送到合并请求的派生分支

只有 `Owners/Maintainers` 可以向合并请求的派生分支推送提交。请使用 Git 仓库的 `ssh-URL`。

```console
$ git fetch ssh_URL branchname
$ git checkout -b branchname FETCH_HEAD
$ git push -u ssh_URL branchname
$ # Edit and commit the changes
$ git push
```

注意事项：

例如，对于 <https://gitlab.com/petsc/petsc/-/merge_requests/8619> 这个合并请求，相关信息如下：

- `MR-NUMBER` = `8619`
- `COMMIT-SHA` = `1b741c341f10772b6231f15a4abcef052bfe2d90`（在“Commits”选项卡中，复制 HEAD 提交的 SHA）
- `URL with branchname` = `https://gitlab.com/paul.kuehner/petsc/-/tree/add-tao-get-constraints`（在“Source branch”处复制链接）
- `URL` = `https://gitlab.com/paul.kuehner/petsc`
- `ssh-URL` = `git@gitlab.com:paul.kuehner/petsc.git`
- `branchname` = `add-tao-get-constraints`

