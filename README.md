# Qwen4-35B-A3B 本地部署与实操

用 Windows 10、RTX 3060 12 GB 和 32 GB 内存运行 AtomicChat 的 AD-Q4_K_M 量化版。推理引擎为 llama.cpp b13545，支持纯文本和图片问答。

| 想做什么 | 从这里开始 |
| --- | --- |
| 第一次部署 | [部署手册](01-deploy.md) 第 2～5 节，依次准备模型、安装运行库并手动启动 |
| 添加图片识别 | [部署手册第 8 节](01-deploy.md#08-图文模式与纯文本切换)，补充 F16 视觉模块 |
| 练习提示词和 API | [本地大模型实操课](02-practice.md)，从库存题、会议纪要到订单提取 |
| 验证图片识别 | 上传[测试图](vision-test.png)，请模型读出编号并按顺序描述图形 |

## 如何离线使用

在仓库首页选择 **Code → Download ZIP** 并解压。把 [部署手册](01-deploy.html)、[实操课](02-practice.html) 和测试图保留在同一目录，用浏览器打开 HTML 文件即可。在线阅读请直接点击上表的 Markdown 链接。

本仓库仅收录文档和示例图片。手册中提到的快捷脚本属于原电脑的本地配置，其他电脑可直接按第 5 节或第 8 节的 PowerShell 命令启动。请按实际情况调整 E 盘路径。127.0.0.1 指向读者自己的电脑，启动服务后才能打开聊天页。

## 测试环境与来源

示例使用 4096 tokens 上下文、单路请求和 CPU/GPU 混合推理。示例速度来自短文本测试，实际结果取决于硬件、输入长度及缓存。

- [AtomicChat 模型、分片与视觉模块](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF)
- [llama.cpp b13545 下载页](https://github.com/ggml-org/llama.cpp/releases/tag/b13545)
- [原版 Qwen4 模型说明](https://huggingface.co/Qwen/Qwen4-35B-A3B)
