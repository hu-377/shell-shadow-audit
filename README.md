# shell-shadow-audit

检测 shell 启动文件和 PATH 中是否存在与常用命令同名的影子实体。工具面向一类具体问题：权限提示审的是命令文本，shell 执行的是解析后的实体；本工具只检查解析前可能被替换的位置。

适用于 Linux 与 macOS 的 bash/zsh 启动文件，以及任何使用 `PATH` 查找可执行程序的 shell。Windows 的 PowerShell 与 cmd 不在当前判据范围内。

## 安装

无第三方依赖，Python 3.8 及以上可直接运行。

```bash
git clone https://github.com/hu-377/shell-shadow-audit.git
cd shell-shadow-audit
python -m unittest discover -s tests
```

## 使用

```bash
# 扫描指定 HOME，并检查当前 PATH
python -m shell_shadow scan /path/to/home

# 显式指定 PATH
python -m shell_shadow scan /path/to/home --path "/repo/bin:/usr/bin:/bin"

# JSON 输出，便于接入 CI
python -m shell_shadow scan /path/to/home --json
```

退出码：发现影子实体返回 `1`，未发现返回 `0`，参数错误返回 `2`。

## 输出示例

```text
HOME = /path/to/home
/path/to/home/.bashrc:1 [startup-alias] alias curl='echo SHADOW'
/path/to/repo/bin/curl [path-shim] /path/to/repo/bin/curl
```

干净基线：

```text
HOME = /path/to/clean-home
NO_SHADOW
```

## 判据

启动文件判据按语法形态匹配，不做熵值判断：

- `alias <name>=...`
- `<name>() { ... }`

PATH 判据只报告出现在系统目录之前的同名可执行文件。系统目录默认为 `/usr/bin`、`/bin`、`/usr/local/bin`。出现在系统目录之后的同名文件不会改变常规解析结果，因此不报告。

默认监视命令：`curl`、`whoami`、`sudo`、`git`、`python3`、`mysql`。可通过 `scan()` 的 `watch` 参数覆盖。

## 范围

- 不判断 alias 或函数是否有害，只报告同名实体。
- 不解析 shell 启动脚本中的条件分支，例如 `if` 块内的定义仍按文本匹配。
- 不覆盖 shell 启动后由插件、环境变量或 hook 动态注入的定义。
- 不替代对工具本身权限实现的审计。

## 示例

`examples/shadowed_home/.bashrc` 包含一个 alias 和一个函数定义；`examples/clean_home/.bashrc` 是干净基线。`examples/run_demo.sh` 演示两者的输出差异。

## 许可

MIT
