(ch_buildsystem)=

# BuildSystem

`BuildSystem`（位于 `config/BuildSystem`）在用 make 编译 PETSc 之前配置 PETSc。它很像 [GNU Autoconf (configure)](https://www.gnu.org/savannah-checkouts/gnu/autoconf/manual/autoconf-2.71/html_node/index.html#Top)，但专门为 PETSc 用 Python 编写。

## 什么是构建？

构建阶段将源代码编译为目标文件，存储它们
（通常存储在归档文件中），并链接共享库和可执行文件。这些都是机械性操作，可归结为对文件集合应用构建规则。[Make](http://www.gnu.org/software/make/) 工具非常擅长这项工作。

## 为什么配置是必要的？

`configure` 程序旨在汇集构建阶段所需的所有信息和前提条件。这是一项复杂得多的任务，高度依赖于本地硬件和软件环境。它也是几乎所有构建问题的根源。配置系统最关键的一点不是性能、可扩展性，甚至也不是功能，而是*可调试性*。由于工具损坏、操作系统升级、硬件不兼容、用户错误以及许多其他原因，配置失败至少和成功一样常见。问题诊断是开发和维护时间的唯一最大瓶颈。遗憾的是，当前系统是为优化成功案例而非失败案例而构建的。在 PETSc 中，我们开发了 `BuildSystem` 包，以弥补 Autoconf、CMake 和 SCons 等配置系统的不足。

## 为什么使用 PETSc BuildSystem？

由于目前已有多种配置工具，有必要思考 PETSc 为何还要从零开发另一个工具。下面列出一些特性和设计考量，它们促使我们相比其他方案更倾向于 `BuildSystem`。

### 命名空间

`BuildSystem` 将相关测试集合封装在 Python 模块中，测试结果也保存在这些模块里。因此，结果可通过普通的 Python 命名空间访问。听起来虽然很基础，但 Autoconf、CMake 和 SCons 中除了使用变量名前缀之外，并没有其他命名空间机制，而是使用扁平命名空间。在为编译器和链接器等外部工具构造命令行时，这种倾向再次出现。传统配置工具会把选项汇总到单个桶变量中，例如 `INCLUDE` 或 `LIBS`；而在 `BuildSystem` 中，可以在标志加入命令行之前追踪其来源。CMake 还作了一个不幸的决定：强制所有链接选项解析为完整路径，这会给编译器私有库带来严重问题。

### 显式控制流

上述 `BuildSystem` 配置模块每个模块包含一个 `Configure` 对象，这些模块被显式组织成一个有向无环图
（DAG）。用户通过一次调用 `requires('path.to.other.test', self)` 指示依赖关系，即依赖图中的一条*边*；该调用不仅构建 DAG 结构，还返回 `Configure` 对象。随后，调用者可以使用该对象访问依赖项所运行测试的结果，从而简单地实现测试与结果的封装。

### 多语言测试

`BuildSystem` 维护一个显式的语言栈，因此测试环境可以操作当前语言。只需一次调用，就能使用任意语言运行编译或链接，并自动配备正确的编译器、标志、库等。这种自动化对跨语言测试至关重要，而现有工具对此支持甚少。事实上，这些工具的设计反而会妨碍此类检查。Autoconf 和 CMake 中的 `check_function_exists()` 调用只查找库中是否存在特定符号，在 C++ 和 Microsoft Windows 上会失败；而等效的 `BuildSystem` 测试还可以接收声明。Autoconf 和 CMake 中的 `try_compile()` 测试要求在 `LIBS` 变量中给出完整的库列表，没有好的模块化方式从其他测试获取库。再举一例，如果用户有一个依赖库需要 `libstdc++`，但当前是 C 项目，则没有直接的方法添加该依赖。

### 子包

`BuildSystem` 最复杂、但或许最有用的部分是对依赖包的支持。它提供了一个对象脚手架，用于纳入第三方包（目前已有 100 多个可用），使 PETSc 能够下载并构建该包供 PETSc 使用。该包使用其原生配置和构建系统，并对 Autoconf 和 CMake 包提供专门支持。其他工具中没有类似系统，它们依赖静态声明，例如 `pkg-config` 或 `FindPackage.cmake` 文件；这些声明未经测试，而且常常过时。

### 批处理环境

大多数系统（例如 Autoconf 和 CMake）实际上并不在批处理环境中运行测试，而是要求直接指定，CMake 中称为“平台文件”。这需要人类专家编写和维护平台文件。相比之下，`BuildSystem` 会向批处理系统提交一组动态生成的测试，从而实现自动的跨配置和交叉编译。

### 缓存

缓存通常看似很有吸引力，因为配置可能相当耗时，而且 Autoconf 和 CMake 默认都启用缓存。然而，当配置环境发生变化时，还没有系统能够可靠地使缓存失效。例如，系统中的编译器或库依赖可能已升级。此外，缓存变量之间的依赖关系未被跟踪，因此即使某些变量在升级后得到正确更新，依赖它们的其他变量也可能不会更新。另外，CMake 会把自动发现的信息与用户显式提供的信息混在一起，而后者通常未经测试。

### 简洁性

对于较大的代码库，认知负担通常更大，而我们的观察是，向 Autoconf 和 CMake 添加逻辑往往相当繁琐和冗长，因为它们并未采用现代的高级语言。尽管 `BuildSystem` 本身并未广泛使用，但它具有用 Python 编写的优势，而 Python 是一种广为人知的高级语言。

## 高层组织

最小的 `BuildSystem` 设置由包根目录下的一个 `config` 目录组成，其中包含运行所需的所有 Python 代码（以及 `BuildSystem` 源代码）。至少，`config` 目录包含 `configure.py`，该文件被执行以运行配置过程，以及一个用于包本身的模块。例如，PETSc 包含 `config/PETSc/petsc.py`。通常还会包含一个顶层 `configure` 文件来执行配置，因为这样看起来像 Autotools，

```python
#!/usr/bin/env python3
import os
execfile(os.path.join(os.path.dirname(__file__), 'config', 'configure.py'))
```

`configure.py` 脚本构造一棵配置模块树，并在其上执行配置过程。其最小版本如下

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

PETSc 的 `configure.py` 比这长得多，因为它执行专门的命令行处理、错误处理，并将日志记录与 PETSc 的其余部分集成。

`config/package/Configure.py` 模块决定如何构建 `Configure` 对象树以及如何输出配置信息。该模块的 `configure()` 方法将由顶层创建的 `Framework` 对象运行。一个最小的 `configure()` 方法如下所示

```python
def configure(self):
  self.framework.header          = self.arch.arch+'/include/'+self.project+'conf.h'
  self.framework.makeMacroHeader = self.arch.arch+'/conf/'+self.project+'variables'
  self.framework.makeRuleHeader  = self.arch.arch+'/conf/'+self.project+'rules'

  self.Dump()
  self.logClear()
  return
```

`Dump` 方法遍历配置模块树，并输出构建所需的数据，通常使用 `addMakeMacro()`、`addMakeRule()` 和 `addDefine()` 方法。这些方法将输出汇集到由框架对象定义、并在此 `configure()` 方法开头设置的 include 和 make 文件中。还有一些经常使用的简单信息，我们在初始化器中定义它们，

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

更复杂的配置组装（如 PETSc）会输出一些其他自定义信息，例如关于机器、配置过程的信息，以及用于重新创建配置运行的脚本。

`Package` 配置模块还有另外两个主要功能。首先，可以在 `setupHelp()` 方法中定义顶层选项，

```python
def setupHelp(self, help):
  import nargs
  help.addArgument(self.Project, '-prefix=<path>', nargs.Arg(None, '', 'Specify location to install '+self.Project+' (eg. /usr/local)'))
  help.addArgument(self.Project, '-load-path=<path>', nargs.Arg(None, os.path.join(os.getcwd(), 'modules'), 'Specify location of auxiliary modules'))
  help.addArgument(self.Project, '-with-shared-libraries', nargs.ArgBool(None, 0, 'Make libraries shared'))
  help.addArgument(self.Project, '-with-dynamic-loading', nargs.ArgBool(None, 0, 'Make libraries dynamic'))
  return
```

这使用了 `BuildSystem` 帮助设施，该设施用于为所有配置模块定义选项。第一个参数将这些选项归入以包命名的节中。第二个任务是使用 `setupDependencies()` 方法为配置运行构建模块树。一种简单的方法是显式声明依赖关系，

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

`projectdir` 和 `arch` 模块定义项目根目录和构建名称，以便可以管理多个独立的构建。`Framework.require()` 方法在配置模块的依赖图中创建一条边，并返回模块对象，以便在确定配置信息后对其进行查询。设置头文件前缀会将那些模块内部进行的所有定义路由到我们的包配置头文件。我们还可以根据在文件系统上看到的内容自动创建配置模块，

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

提供者模块根据我们包的设置来定制提供给模块的信息。例如，PETSc 可以使用单精度、双精度或四精度标量类型进行编译，因此有一个 `precisionProvider`。如果包不具备此能力，则可以省略提供者设置。

## 主要对象

### 框架

`config.framework.Framework` 对象作为配置运行的中心控制。它维护所有涉及的配置模块的图，该图也用于跟踪它们之间的依赖关系。它启动运行、汇集结果并处理最终输出。它维护运行中所有可用选项的帮助列表。`setup()` 方法执行通用的 `Script` 设置，然后递归调用所有子模块。`cleanup()` 方法执行最终输出和日志记录操作，

- 替换文件
- 输出配置头文件
- 记录文件系统操作

可以使用 `addChild()` 或 `getChild()` 将子模块添加到 Framework，但更常用的方法是使用 `require()`。这里请求一个模块，如 `getChild()` 所示，但还要求它先于另一个模块运行，通常是执行 `require()` 的那个模块。这提供了一种简单的本地接口来建立子模块之间的依赖关系，并向 Framework 提供子模块的偏序。

提供了一种向后兼容模式，用户在其中指定配置头文件和一组需要经历替换的文件，以模仿 Autoconf 的常见用法。已做了一些小改进：现在所有定义都受到保护，定义和替换允许使用各种前缀，并且函数原型和 typedef 等 C 语言特定构造被移到了单独的头文件中。然而，这并不是未来预期的用法。在同一次运行中由其他模块使用配置模块，为新的构建系统与 Framework 之间的建议交互方式提供了一个模型。如果一个模块需要另一个模块，它只需执行 `require()`。例如，PETSc 用于 hypre 的配置模块需要 MPI 信息，因此包含

```python
self.mpi = self.framework.require("config.packages.MPI", self)
```

注意，将 self 作为最后一个参数传入意味着 MPI 模块将在 hypre 模块之前运行。此外，我们将结果对象保存为 `self.mpi`，以便稍后查询它。hypre 最初可以使用 `self.mpi.found` 测试是否确实找到了 MPI。当 hypre 需要 MPI 库列表来链接测试对象时，该模块可以使用 `self.mpi.lib`。

### Base

`config.base.Configure` 是所有配置对象的基类。它处理多种类型的交互。首先，它提供了允许 Framework 正确初始化它的钩子。Framework 将首先实例化该对象并调用 `setupDependencies()`。所有 `require()` 调用都应在该方法中进行。然后 Framework 将调用 `configure()`。如果成功，该对象将被标记为已配置。其次，所有配置测试都应使用 `executeTest()` 运行，它会格式化输出并为日志添加元数据。

第三，所有涉及预处理、编译、链接和运行的测试都通过 `base` 进行操作。每种操作都提供了两种检查形式。第一种是“输出”形式，旨在提供命令的状态和完整输出。第二种是“检查”形式，将根据状态和输出返回成功或失败的指示。这些例程包括

```python
outputPreprocess(), checkPreprocess(), preprocess()
outputCompile(),    checkCompile()
outputLink(),       checkLink()
outputRun(),        checkRun()
```

这些操作所使用的语言通过一个栈来管理，类似于 Autoconf，使用 `pushLanguage()` 和 `popLanguage()`。我们还提供了一些特殊形式，用于检查有效的编译器和链接器标志，并可选择将它们添加到默认值中。

```python
checkCompilerFlag(), addCompilerFlag()
checkLinkerFlag(),   addLinkerFlag()
```

还可以使用 `getExecutable()` 搜索可执行文件。

运行配置测试后，可以生成各种类型的输出。可以使用 `addDefine()` 向配置头文件添加 #define 语句，`addTypedef()` 和 `addPrototype()` 也会将信息放入该头文件。使用 `addMakeMacro()` 和 `addMakeRule()` 会将 make 宏和规则添加到框架中指定的输出 makefile 中。此外，如有必要，我们提供 `addSubstitution()` 和 `addArgumentSubstitution()` 来模仿 Autoconf 的行为。对象可以定义一个 `headerPrefix` 成员，该成员会被追加到其输出的每个 define 中，并后跟一个下划线。类似地，可以定义一个 `substPrefix`，它适用于该对象的每次替换。typedef 和函数原型被放在单独的头文件中，以容纳 Fortran 等语言，因为其预处理器有时无法处理这些语句。

