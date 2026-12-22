# 从本地 Qwen4 到第一个 AI Agent

用一间虚构仓库，练习让模型读资料、查库存、给建议，并学会检查它哪里会出错。每课都有命令、预期结果和练习。

**已经跑通模型？从[第 3 课](03-roadmap.md)开始。** 第一次接触部署，请先读第 1、2 课。下方实验用 Python 3.10 以上版本，只用标准库。

| 课程 | 这节课能做什么 |
| --- | --- |
| [01 本地部署](01-deploy.md) | 在 Windows 上加载 GGUF，切换文字和图片模式 |
| [02 对话与实操](02-practice.md) | 提取订单、读截图、比较生成参数 |
| [03 四周学习路线](03-roadmap.md) | 判断什么时候用固定流程、RAG 或 Agent，也能找到机器学习和多模态的延伸方向 |
| [04 Python 与 API](04-api.md) | 从第一条命令到看懂一次请求 |
| [05 给模型查资料](05-rag.md) | 查询补货制度，验证引用，处理资料缺失 |
| [06 手写只读 Agent](06-agent.md) | 追踪工具调用、观察回传结果、增加一种商品 |
| [07 评测与毕业项目](07-evaluation.md) | 练习故障定位、边界测试和只读数据库设计 |

## 五分钟实验

下载并解压仓库，在 [agent_lab.py](agent_lab.py) 所在文件夹打开 PowerShell。第一行测试无需运行模型，后三行需要本机服务监听 127.0.0.1:8080，模型名为 qwen4-local。准备步骤见[第 4 课](04-api.md)。

~~~powershell
python -B -m unittest -v test_agent_lab
python agent_lab.py chat "什么是可用库存？"
python agent_lab.py rag "矿泉水什么时候补货？运费谁付？"
python agent_lab.py agent
~~~

最后一条命令会让模型查两次资料。先算 288 − 36 = 252 瓶，再查 R1。可用量低于 260，需要补到 300，所以应补 **48 瓶**。试试把现有量改成 296，看看为什么这次恰好不用补。

示例只读取脚本内的虚构数据，不连接真实仓库，不执行下单。通过 [9 项离线测试](test_agent_lab.py) 只能证明被测程序逻辑符合预期，模型回答还需要用[实测题单](07-evaluation.md)核对。

## 原部署环境与离线手册

用 Windows 10、RTX 3060 12 GB 和 32 GB 内存运行 AtomicChat 的 AD-Q4_K_M 量化版。推理引擎为 llama.cpp b13545，支持纯文本和图片问答。

| 想做什么 | 从这里开始 |
| --- | --- |
| 第一次部署 | [部署手册](01-deploy.md) 第 2～5 节，依次准备模型、安装运行库并手动启动 |
| 添加图片识别 | [部署手册第 8 节](01-deploy.md#08-图文模式与纯文本切换)，补充 F16 视觉模块 |
| 练习提示词和 API | [本地大模型实操课](02-practice.md)，从库存题、会议纪要到订单提取 |
| 验证图片识别 | 上传[测试图](vision-test.png)，请模型读出编号并按顺序描述图形 |

## 如何离线使用

在仓库首页选择 **Code → Download ZIP** 并解压。把 [部署手册](01-deploy.html)、[实操课](02-practice.html) 和测试图保留在同一目录，用浏览器打开 HTML 文件即可。在线阅读请直接点击上表的 Markdown 链接。

本仓库提供教程、示例图片和 Python 实验代码，不含模型权重或本机启动器。手册中提到的快捷脚本属于原电脑的本地配置，其他电脑可直接按第 5 节或第 8 节的 PowerShell 命令启动。请按实际情况调整 E 盘路径。127.0.0.1 指向读者自己的电脑，启动服务后才能打开聊天页。

## 测试环境与来源

示例使用 4096 tokens 上下文、单路请求和 CPU/GPU 混合推理。示例速度来自短文本测试，实际结果取决于硬件、输入长度及缓存。

- [AtomicChat 模型、分片与视觉模块](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF)
- [llama.cpp b13545 下载页](https://github.com/ggml-org/llama.cpp/releases/tag/b13545)
- [原版 Qwen4 模型说明](https://huggingface.co/Qwen/Qwen4-35B-A3B)
