(mr_fork)=

# 检出合并请求的 fork 分支

`Developers` 有时需要检出并构建合并请求 fork 分支中的更改。可以使用以下任一方法：

- 检出分支 HEAD 的 `COMMIT-SHA`。它可在合并请求网页的“Commits”选项卡中找到。

  ```console
  $ git fetch origin <COMMIT-SHA>
  $ git checkout FETCH_HEAD
  ```

- 使用仓库 `URL` 检出分支。`URL with branchname` 可在合并请求网页上作为“Source branch”超链接找到。

  ```console
  $ git fetch <URL> <branchname>
  $ git checkout FETCH_HEAD
  ```

- 设置本地 Git 克隆，以便通过 `MR-NUMBER` 访问合并请求分支。为此，请在 `.git/config` 中使用以下内容：

  ```console
  [remote "origin"]
        url = https://gitlab.com/petsc/petsc.git
        pushurl = git@gitlab.com:petsc/petsc.git
        fetch = +refs/heads/*:refs/remotes/origin/*
        fetch = +refs/merge-requests/*:refs/remotes/origin/merge-requests/*
  ```

  现在，可以检出该分支：

  ```console
  $ git fetch
  $ git checkout origin/merge-requests/<MR-NUMBER>/head
  ```

# 将更改提交并推送到合并请求的 fork 分支

只有 `Owners/Maintainers` 可以向合并请求的 fork 分支推送提交。此处，请使用 `ssh-URL` 作为 Git 仓库。

```console
$ git fetch ssh_URL branchname
$ git checkout -b branchname FETCH_HEAD
$ git push -u ssh_URL branchname
$ # Edit and commit the changes
$ git push
```

注意事项：

例如，当`merge request`位于<https://gitlab.com/petsc/petsc/-/merge_requests/8619>时，我们有：

- `MR-NUMBER` = `8619`
- `COMMIT-SHA` = `1b741c341f10772b6231f15a4abcef052bfe2d90`（从“Commits”选项卡的HEAD提交中“复制提交SHA”）
- `URL with branchname` = `https://gitlab.com/paul.kuehner/petsc/-/tree/add-tao-get-constraints`（“源分支”的“复制链接”）
- `URL` = `https://gitlab.com/paul.kuehner/petsc`
- `ssh-URL` = `git@gitlab.com:paul.kuehner/petsc.git`
- `branchname` = `add-tao-get-constraints`

