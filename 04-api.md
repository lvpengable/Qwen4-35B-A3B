[路线图](03-roadmap.md) · [下一课：知识库](05-rag.md)

# 04 ｜ 从网页聊天到 Python 调用

**本课目标**　关掉聊天网页，仍能让 Python 给本机 Qwen4 发消息。代码只用 Python 标准库，不用 pip，不需要云端密钥。

## 1. 准备四样东西

1. 按[部署手册第 5 节](01-deploy.md)启动 llama-server。已部署的电脑可以双击原来的 01 或 05，两个模式都支持文本。服务已经运行时不要重复启动。
2. 在 GitHub 仓库首页点 **Code → Download ZIP**，解压。打开看到 [agent_lab.py](agent_lab.py) 和 [test_agent_lab.py](test_agent_lab.py) 的那一层文件夹。
3. 在文件夹地址栏输入 powershell 并回车。下面每个命令都在这个窗口里执行。
4. 检查 Python，推荐 3.12，最低 3.10。若运行 python 打开了商店或没有版本号，可试 py -3，或安装 [Python 官方 Windows 版本](https://www.python.org/downloads/windows/) 后重新开窗口。使用 py -3 时，把后文命令开头的 python 全部换成 py -3。

~~~powershell
python --version
Get-ChildItem *.py
curl.exe --noproxy "*" http://127.0.0.1:8080/health
curl.exe --noproxy "*" http://127.0.0.1:8080/v1/models
~~~

应当看到两个脚本、状态 ok 和模型名 qwen4-local。若端口或别名不同，修改 agent_lab.py 顶部的 BASE 和 MODEL。BASE 只写到端口，程序自己拼接路径。不要把本机接口暴露给公网。

## 2. 第一条命令

~~~powershell
python agent_lab.py chat "用两句话说明什么是库存预留，举一个例子。"
~~~

合理的回答会解释“货还在仓库，但已经留给其他订单”。本机测试里，模型有时会在要求一句话后继续举例。这正是需要验证输出格式的原因。

再试两次：

~~~powershell
python agent_lab.py chat "记住我的订单号是 DEMO-731。"
python agent_lab.py chat "刚才的订单号是什么？"
~~~

每次命令都开一个新进程，第二次没有携带第一次的消息。即使偶然猜中，也不能据此断定有跨会话记忆。要实现多轮对话，程序需要保留 messages 并在下一轮带上相关历史。

## 3. 用五行 Python 理解库存

在同一个窗口输入 python，看到 >>> 后逐行输入。最后一行会退出解释器。

~~~python
item = "矿泉水"
inventory = {"矿泉水": (288, 36)}
total, reserved = inventory[item]
print(total - reserved)
exit()
~~~

字典用商品名找记录，元组把两个数放在一起，等号左边按顺序拆开。预期输出 252。将 reserved 改成 40 再算一次，应该变成 248。正式脚本还为每种商品加了单位。

## 4. 读懂一次请求

打开 [源代码](agent_lab.py)，搜索 def chat。HTTP 是程序对话的规则，POST 表示向接口提交内容，JSON 是这次提交的数据格式。下面是简化的请求体。

~~~json
{
  "model": "qwen4-local",
  "messages": [{"role": "user", "content": "你好"}],
  "temperature": 0,
  "max_tokens": 320
}
~~~

| 代码 | 发生的事情 |
| --- | --- |
| json.dumps 和 encode | 把 Python 字典转换成 JSON 字符串，再编码成 UTF-8 字节 |
| Request | 指定本地地址、请求体及数据类型 |
| ProxyHandler({}) | 这个示例直连回环地址，避免把请求交给系统代理 |
| json.load(response) | 将返回的 JSON 还原成 Python 数据 |
| choices[0] → message → content | 从第一条候选消息取正文。若模型请求工具，要看 tool_calls |

temperature 为 0 便于对照实验，不保证每次逐字相同。max_tokens 限制生成长度；4096 的上下文还包含问题、工具说明和历史。

## 5. 出错时按这一顺序检查

| 现象 | 下一步 |
| --- | --- |
| 找不到脚本 | 用 Get-Location 和 Get-ChildItem *.py 确认在解压目录 |
| 连接被拒绝 | 查 /health，确认模型已启动且端口正确 |
| HTTP 503 | 等待模型加载。若持续发生，查启动日志 |
| 400 或 404 | 检查路径、模型别名和请求格式。先跑 chat 再试 agent |
| 中文显示异常 | 在 PowerShell 里执行下方两行，再运行脚本 |
| 超时或输出截断 | 先问一个短问题；检查是否有其他任务；不要无限增加输出长度 |

~~~powershell
chcp 65001
$env:PYTHONUTF8="1"
~~~

**验收题**　如果 /health 返回 ok，但只报找不到 agent_lab.py，该重装模型吗？不用。服务已经正常响应，先检查当前文件夹。
