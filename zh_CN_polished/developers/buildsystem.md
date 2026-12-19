(ch_buildsystem)=

# BuildSystem

`BuildSystem`（位于 `config/BuildSystem`）在用 make 编译 PETSc 之前配置 PETSc。它很像 [GNU Autoconf (configure)](https://www.gnu.org/savannah-checkouts/gnu/autoconf/manual/autoconf-2.71/html_node/index.html#Top)，但专门为 PETSc 用 Python 编写。

## 什么是构建？

构建阶段将源代码编译为目标文件，存储它们
（通常存储在归档文件中），并链接共享库和可执行文件。这些都是机械性操作，可归结为对文件集合应用构建规则。[Make](http://www.gnu.org/software/make/) 工具非常擅长这项工作。

## 为什么配置是必要的？

`configure` 程序旨在汇集构建阶段所需的所有信息和前提条件。这是一项复杂得多的任务，高度依赖于本地硬件和软件环境。它也是几乎所有构建问题的根源。配置系统最关键的一点不是性能、可扩展性，甚至也不是功能，而是*可调试性*。由于工具损坏、操作系统升级、硬件不兼容、用户错误以及许多其他原因，配置失败至少和成功一样常见。问题诊断是开发和维护中最主要的时间瓶颈。遗憾的是，当前系统是为优化成功案例而非失败案例而构建的。在 PETSc 中，我们开发了 `BuildSystem` 包，以弥补 Autoconf、CMake 和 SCons 等配置系统的不足。

## 为什么使用 PETSc BuildSystem？

由于目前已有多种配置工具，有必要思考 PETSc 为何还要从零开发另一个工具。下面列出一些特性和设计考量，它们促使我们相比其他方案更倾向于 `BuildSystem`。

### 命名空间

`BuildSystem` 将相关测试集合封装在 Python 模块中，测试结果也保存在这些模块里。因此，结果可通过普通的 Python 命名空间访问。听起来虽然很基础，但 Autoconf、CMake 和 SCons 中除了使用变量名前缀之外，并没有其他命名空间机制，而是使用扁平命名空间。在为编译器和链接器等外部工具构造命令行时，这种倾向再次出现。传统配置工具会把选项汇总到单一变量中，例如 `INCLUDE` 或 `LIBS`；而在 `BuildSystem` 中，可以在标志加入命令行之前追踪其来源。CMake 还作了一个不幸的决定：强制所有链接选项解析为完整路径，这会给编译器自带的私有库带来严重问题。

### 显式控制流

上述 `BuildSystem` 配置模块每个模块包含一个 `Configure` 对象，这些模块被显式组织成一个有向无环图
（DAG）。用户通过一次调用 `requires('path.to.other.test', self)` 指示依赖关系，即依赖图中的一条*边*；该调用不仅构建 DAG 结构，还返回 `Configure` 对象。随后，调用者可以使用该对象访问依赖项所运行测试的结果，从而简单地实现测试与结果的封装。

### 多语言测试

`BuildSystem` 维护一个显式的语言栈，测试环境可以据此切换当前语言。只需一次调用，就能使用任意语言进行编译或链接，并自动选用相应的编译器、标志和库等。这种自动化对跨语言测试至关重要，而现有工具对此支持有限。事实上，这些工具的设计反而妨碍了此类检查。Autoconf 和 CMake 中的 `check_function_exists()` 只检查库中是否存在特定符号，在 C++ 和 Microsoft Windows 上会失败；而 `BuildSystem` 中的对应测试还可以接受函数声明。Autoconf 和 CMake 中的 `try_compile()` 要求在 `LIBS` 变量中列出所有库，无法方便地以模块化方式获取其他测试所需的库。再举一例：如果某个依赖库需要 `libstdc++`，而用户正在构建 C 项目，就没有简便的方法添加这一依赖。

### 子包

`BuildSystem` 最复杂、但或许也最有用的部分，是对依赖包的支持。它提供了一套对象框架，用于集成第三方包（目前可用的包已超过 100 个），使 PETSc 能够下载并构建这些包，以供自身使用。集成时会使用包自带的配置和构建系统，并对采用 Autoconf 或 CMake 的包提供专门支持。其他工具没有类似的机制，而是依赖 `pkg-config` 或 `FindPackage.cmake` 文件等静态声明；这些声明未经测试，也常会过时。

### 批处理环境

大多数系统（例如 Autoconf 和 CMake）实际上不会在批处理环境中运行测试，而是要求用户直接指定配置；在 CMake 中，这种配置通过“平台文件”提供。因此，平台文件需要由熟悉相关环境的专家编写和维护。相比之下，`BuildSystem` 会向批处理系统提交一组动态生成的测试，从而支持自动进行跨配置和交叉编译。

### 缓存

配置过程可能相当耗时，因此缓存看起来很有吸引力；Autoconf 和 CMake 也都默认启用缓存。然而，当配置环境发生变化时，没有系统能够可靠地使缓存失效。例如，系统中的编译器或库依赖可能已经升级。此外，系统不会跟踪缓存变量之间的依赖关系，因此即使某些变量在升级后得到正确更新，依赖这些变量的其他变量也可能不会更新。CMake 还会混合自动发现的信息与用户显式提供的信息，而后者通常未经测试。

### 简洁性

对于较大的代码库，认知负担通常更重。我们的经验是，在 Autoconf 和 CMake 中添加逻辑往往既繁琐又冗长，因为它们没有采用现代高级语言。`BuildSystem` 虽然并未被广泛使用，但它以 Python 编写，而 Python 是一种广为人知的高级语言。

## 高层组织

最小的 `BuildSystem` 配置由包根目录下的 `config` 目录构成，其中包含运行配置所需的全部 Python 代码（包括 `BuildSystem` 源代码）。至少，`config` 目录中应包含用于启动配置过程的 `configure.py`，以及一个定义该包的模块。例如，PETSc 包含 `config/PETSc/petsc.py`。通常还会在顶层提供一个 `configure` 文件来启动配置，因为这样看起来更像 Autotools，

```python
#!/usr/bin/env python3
import os
execfile(os.path.join(os.path.dirname(__file__), 'config', 'configure.py'))
```

`configure.py` 脚本会构建配置模块树，并据此执行配置流程。最精简的实现如下：

```python
package = 'PETSc'

def configure(configure_options):
  # Command line arguments take precedence (but don't destroy argv[0])
  sys.argv = sys.argv[:1] + configure_options + sys.argv[1:]
  framework = config.framework.Framework(['--configModules='+package+'.Configure', '--optionsModule='+package+'.compilerOptions']+sys.argv[1:], loadArgDB = 0)
  framework.setup()
  framework.configure(out = sys.stdout)
  framework.storeSubstitutions(framework.argDB)
  framework.printSummary()
  framework.argDB.save(force = True)
  framework.logClear()
  framework.closeLog()

if __name__ == '__main__':
  configure([])
```

PETSc 的 `configure.py` 要长得多，因为它还负责专门的命令行处理和错误处理，并将日志记录集成到 PETSc 的其余部分中。

`config/package/Configure.py` 模块负责构建 `Configure` 对象树并输出配置信息。顶层创建的 `Framework` 对象会调用该模块的 `configure()` 方法。最简的实现如下：

```python
def configure(self):
  self.framework.header          = self.arch.arch+'/include/'+self.project+'conf.h'
  self.framework.makeMacroHeader = self.arch.arch+'/conf/'+self.project+'variables'
  self.framework.makeRuleHeader  = self.arch.arch+'/conf/'+self.project+'rules'

  self.Dump()
  self.logClear()
  return
```

`Dump` 方法会遍历配置模块树，输出构建所需的数据，通常会调用 `addMakeMacro()`、`addMakeRule()` 和 `addDefine()`。这些方法将内容写入框架对象指定的头文件和 make 文件；相关文件路径在此 `configure()` 方法开头设置。其他一些常用的简单信息则在初始化器中定义：

```python
def __init__(self, framework):
  config.base.Configure.__init__(self, framework)
  self.Project      = 'PETSc'
  self.project      = self.Project.lower()
  self.PROJECT      = self.Project.upper()
  self.headerPrefix = self.PROJECT
  self.substPrefix  = self.PROJECT
  self.framework.Project = self.Project
  return
```

PETSc 这类更复杂的配置组装还会输出其他自定义信息，例如有关机器和配置过程的信息，以及用于重现配置过程的脚本。

`Package` 配置模块还有两个主要功能。首先，可以在 `setupHelp()` 方法中定义顶层选项：

```python
def setupHelp(self, help):
  import nargs
  help.addArgument(self.Project, '-prefix=<path>', nargs.Arg(None, '', 'Specify location to install '+self.Project+' (eg. /usr/local)'))
  help.addArgument(self.Project, '-load-path=<path>', nargs.Arg(None, os.path.join(os.getcwd(), 'modules'), 'Specify location of auxiliary modules'))
  help.addArgument(self.Project, '-with-shared-libraries', nargs.ArgBool(None, 0, 'Make libraries shared'))
  help.addArgument(self.Project, '-with-dynamic-loading', nargs.ArgBool(None, 0, 'Make libraries dynamic'))
  return
```

这里使用 `BuildSystem` 的帮助机制，为所有配置模块定义选项。第一个参数指定这些选项所属的节，并以包名命名该节。接下来，使用 `setupDependencies()` 方法为本次配置运行构建模块依赖树。一种简单的做法是显式声明依赖关系，

```python
def setupDependencies(self, framework):
    config.base.Configure.setupDependencies(self, framework)
    self.setCompilers  = framework.require('config.setCompilers',                self)
    self.arch          = framework.require(self.Project+'.utilities.arch',       self.setCompilers)
    self.projectdir    = framework.require(self.Project+'.utilities.projectdir', self.arch)
    self.compilers     = framework.require('config.compilers',                   self)
    self.types         = framework.require('config.types',                       self)
    self.headers       = framework.require('config.headers',                     self)
    self.functions     = framework.require('config.functions',                   self)
    self.libraries     = framework.require('config.libraries',                   self)

    self.compilers.headerPrefix  = self.headerPrefix
    self.types.headerPrefix      = self.headerPrefix
    self.headers.headerPrefix    = self.headerPrefix
    self.functions.headerPrefix  = self.headerPrefix
    self.libraries.headerPrefix  = self.headerPrefix
```

`projectdir` 和 `arch` 模块分别定义项目根目录和构建名称，以便管理多个相互独立的构建。`Framework.require()` 方法会在配置模块的依赖图中添加一条依赖边，并返回相应的模块对象，供后续查询其配置信息。设置头文件前缀后，这些模块中生成的所有宏定义都会写入本软件包的配置头文件。我们还可以根据文件系统中的内容自动创建配置模块，

```python
for utility in os.listdir(os.path.join('config', self.Project, 'utilities')):
  (utilityName, ext) = os.path.splitext(utility)
  if not utilityName.startswith('.') and not utilityName.startswith('#') and ext == '.py' and not utilityName == '__init__':
    utilityObj                    = self.framework.require(self.Project+'.utilities.'+utilityName, self)
    utilityObj.headerPrefix       = self.headerPrefix
    utilityObj.archProvider       = self.arch
    utilityObj.languageProvider   = self.languages
    utilityObj.precisionProvider  = self.scalartypes
    utilityObj.installDirProvider = self.installdir
    utilityObj.externalPackagesDirProvider = self.externalpackagesdir
    setattr(self, utilityName.lower(), utilityObj)
```

提供者模块会根据本软件包的设置，定制提供给模块的信息。例如，PETSc 可以使用单精度、双精度或四精度标量类型进行编译，因此需要设置 `precisionProvider`。如果某个软件包不具备这种能力，可以省略相应的提供者设置。

## 主要对象

### 框架

`config.framework.Framework` 对象是配置运行的中央控制对象。它维护所有参与配置的模块及其依赖关系图，用于跟踪模块间的依赖。它负责启动配置运行、汇总结果并处理最终输出，也维护本次运行中所有可用选项的帮助列表。`setup()` 方法执行通用的 `Script` 设置，然后递归调用所有子模块的 `setup()` 方法。`cleanup()` 方法负责最终输出和日志记录操作，

- 替换文件
- 输出配置头文件
- 记录文件系统操作

可以使用 `addChild()` 或 `getChild()` 向 Framework 添加子模块，但更常用的是 `require()`。与 `getChild()` 一样，`require()` 会请求一个模块；不同的是，它还会要求该模块先于另一个模块运行，通常是先于调用 `require()` 的模块。这提供了一种简便的局部接口，用于建立子模块之间的依赖关系，并为 Framework 中的子模块确定偏序。

提供了一种向后兼容模式：用户可以指定配置头文件以及需要执行替换的一组文件，以贴近 Autoconf 的常见用法。该模式也做了一些改进：所有宏定义现在都有保护，各种宏定义和替换项都可以使用前缀，函数原型和 typedef 等 C 语言特有的内容则会移到单独的头文件中。不过，这并非未来推荐的用法。在同一次运行中让其他模块使用配置模块，才是新构建系统与 Framework 交互的推荐模式。如果一个模块依赖另一个模块，只需调用 `require()`。例如，PETSc 中用于配置 hypre 的模块需要 MPI 信息，因此包含以下代码：

```python
self.mpi = self.framework.require("config.packages.MPI", self)
```

注意，将 `self` 作为最后一个参数传入，意味着 MPI 模块会先于 hypre 模块运行。此外，我们将返回的对象保存为 `self.mpi`，以便之后查询。hypre 可以先通过 `self.mpi.found` 检查是否找到了 MPI；在需要 MPI 库列表来链接测试对象时，则可以使用 `self.mpi.lib`。

### Base

`config.base.Configure` 是所有配置对象的基类，负责处理几类交互。首先，它提供钩子，以便 Framework 正确初始化配置对象。Framework 会先实例化对象并调用 `setupDependencies()`；所有 `require()` 调用都应放在此方法中。随后，Framework 会调用 `configure()`。如果该方法成功，对象就会被标记为已配置。其次，所有配置测试都应通过 `executeTest()` 运行；该方法会格式化输出，并为日志添加元数据。

第三，所有涉及预处理、编译、链接和运行的测试都通过 `base` 中的例程执行。每种操作都提供两种形式：第一种是“输出”形式，用于返回命令的状态和完整输出；第二种是“检查”形式，根据状态和输出判断操作成功还是失败。相关例程包括：

```python
outputPreprocess(), checkPreprocess(), preprocess()
outputCompile(),    checkCompile()
outputLink(),       checkLink()
outputRun(),        checkRun()
```

这些操作所用的语言通过栈来管理，方式类似 Autoconf；使用 `pushLanguage()` 和 `popLanguage()` 切换语言。我们还提供了专门的函数，用于检查编译器和链接器标志是否有效，并可选择将有效标志加入默认标志中。

```python
checkCompilerFlag(), addCompilerFlag()
checkLinkerFlag(),   addLinkerFlag()
```

还可以使用 `getExecutable()` 搜索可执行文件。

运行配置测试后，可以生成多种输出。`addDefine()` 可将 `#define` 语句添加到配置头文件中；`addTypedef()` 和 `addPrototype()` 也会向该文件添加相应信息。`addMakeMacro()` 和 `addMakeRule()` 则会将 make 宏和规则添加到框架指定的输出 Makefile 中。此外，如有需要，还可以使用 `addSubstitution()` 和 `addArgumentSubstitution()` 实现与 Autoconf 类似的替换功能。对象可以定义 `headerPrefix` 成员，为其输出的每个定义添加此前缀，并在前缀后加下划线。类似地，也可以定义 `substPrefix`，为该对象的每项替换添加前缀。typedef 和函数原型会写入单独的头文件，以兼容 Fortran 等语言；这些语言的预处理器有时无法处理此类语句。

