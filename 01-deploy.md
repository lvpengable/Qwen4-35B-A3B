[返回目录](README.md) · [离线版](01-deploy.html)

# Qwen4 本地部署手册

从两份 GGUF 文件到第一次中文问答。日常使用看第 1 节，换电脑或重装从第 2 节开始。

## 01 日常启动与停止

打开 `E:\AI\Qwen4`。已完成部署的电脑可以用下面四个常用入口，图文模式请看第 8 节。重启后不用重新下载，也不用每次解压。

| 双击文件 | 会发生什么 |
| --- | --- |
| 01-启动聊天.cmd | 在后台启动服务，等健康检查通过，再用默认浏览器打开聊天页。若处于图文模式会切回纯文本，同模式时只打开页面。 |
| 02-查看状态.cmd | 查看健康状态、显存和最近几行日志。ok 表示服务就绪。 |
| 03-测试问答.cmd | 自动发送一道库存题，显示回答和速度。正确答案是 252 瓶。 |
| 04-停止模型.cmd | 结束这套启动器对应的服务。先等回答结束并保存重要内容，再停止。 |

> 浏览器地址　[http://127.0.0.1:8080/](http://127.0.0.1:8080/)。只有本机能访问。没有设置开机自启，关闭网页不会自动释放模型。

下面从第 2 节开始讲重装。即使没有这六个入口，只要模型和程序齐全，也可以直接按第 5 节启动。

## 02 认清三类文件

~~~text
E:\AI\
  Models\Qwen4-35B-Uncensored\   两个 GGUF 分片
  packages\                     两个安装压缩包
  llama-b13545\                 推理程序与 DLL
  Qwen4\                        六个入口、local.ps1、日志、手册
~~~

模型保存参数，llama-server.exe 负责计算并提供网页，启动脚本帮你把命令和检查串起来。以后三者可以分开更新。优先备份模型和安装包，重装时直接复制回来。

### 检查新电脑

打开 Windows PowerShell，输入下面的命令。第一条应看到 NVIDIA 显卡和驱动；第二条显示 E 盘可用空间。

~~~powershell
nvidia-smi
Get-PSDrive E | Select-Object Name,Free
~~~

这套配置基于 Windows 10 x64、RTX 3060 12 GB、驱动 560.94、Xeon E5-2696 v3 和 32 GB 内存。全新下载并解压时建议预留至少 50 GB SSD 空间。若换盘，手动命令和 local.ps1 中的路径都要更新。建议沿用无空格目录。

## 03 准备模型并查验完整性

已有完整文件可跳过下载。需要重下时，打开 [AtomicChat 文件列表](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF/tree/main)，选择同一版本的 AD-Q4_K_M 两片，分别点下载。不要混用不同版本的同名分片。基础运行不需要额外 LoRA。

~~~text
Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00001-of-00002.gguf
Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00002-of-00002.gguf
~~~

在资源管理器中打开“查看 → 文件扩展名”。两片放在同一个文件夹，移除浏览器重复下载产生的 (1) 后缀。不要将 .part 或 .crdownload 直接改名当作成品。

~~~powershell
Set-Location E:\AI\Models\Qwen4-35B-Uncensored
Get-ChildItem *.gguf | Select-Object Name,Length
Get-FileHash *.gguf -Algorithm SHA256 | Format-List Path,Hash
~~~

本次第一片 24,496,398,624 字节，第二片 14,080,315,584 字节。下面两行依次为两片的 SHA-256，大小写不影响比较。大文件计算可能需要几分钟。

~~~text
0348b2cef11d8364a3c24da4ff85bcedda56e1d2bf32a8c6920f3045b107eb82
4efe6316660dd33f098820555c7f94b5c4d8c895421185b228314be08c8fd651
~~~

若仓库后续更新，请用对应版本文件页的 SHA-256。下载中断时在原下载工具里点继续。使用 curl 下载时可运行下方命令，重试时保持目录和文件名一致。示例只下载第一片，第二片把 00001 改为 00002。

~~~powershell
$n='Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00001-of-00002.gguf'
curl.exe -fL --retry 5 -C - -o "$n.part" "https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF/resolve/main/$n"
Get-FileHash "$n.part" | Format-List Hash
~~~

确认哈希匹配且没有同名成品后，执行 `Rename-Item "$n.part" $n`。不要让两个下载工具同时写一个文件。

## 04 安装推理引擎

本机使用 [llama.cpp b13545 发布页](https://github.com/ggml-org/llama.cpp/releases/tag/b13545)。打开 Assets，必要时展开全部文件，选择下面两个 Windows x64 CUDA 12.4 压缩包。已有 E 盘备份就用备份。不要混入 ARM64、CUDA 13 或其他构建的 DLL。

~~~text
llama-b13545-bin-win-cuda-12.4-x64.zip
cudart-llama-bin-win-cuda-12.4-x64.zip
~~~

第一个包含程序及 GPU 后端，第二个是配套运行库。完整解压到同一个新目录，保留包内文件结构。以下命令用于空目录重装。已有服务时先停止，避免正在使用的 DLL 被覆盖。

~~~powershell
$d='E:\AI\llama-b13545'
Expand-Archive 'E:\AI\packages\llama-b13545-bin-win-cuda-12.4-x64.zip' -DestinationPath $d
Expand-Archive 'E:\AI\packages\cudart-llama-bin-win-cuda-12.4-x64.zip' -DestinationPath $d
Set-Location $d
.\llama-server.exe --version
.\llama-server.exe --list-devices
~~~

应能看到 RTX 3060。若只列出 CPU，先检查运行库位置和驱动。nvidia-smi 顶部的 CUDA 12.6 表示驱动所支持的 CUDA 版本上限，使用本套预编译包无需另装完整开发工具包。

## 05 不用启动器，手动跑通

如果已用 01 启动，先用 04 停止，避免端口和显存冲突。新开 PowerShell，粘贴以下三行。保持窗口开着。手动运行时在这个窗口按 Ctrl + C 停止。

~~~powershell
Set-Location E:\AI\llama-b13545
$model='E:\AI\Models\Qwen4-35B-Uncensored\Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00001-of-00002.gguf'
.\llama-server.exe -m $model --alias qwen4-local --host 127.0.0.1 --port 8080 --offline --cors-origins localhost -lv 4 --load-mode mmap --lazy-mode on --fit on --fit-target 1536 -c 4096 -np 1 -t 12 -tb 16 -b 256 -ub 128 -fa on --jinja --reasoning off --no-warmup --no-mmproj
~~~

等服务完成加载，再在浏览器打开 [聊天页面](http://127.0.0.1:8080/)。如果页面还在加载，可稍后刷新。另开一个 PowerShell 窗口检查健康状态和显存。

~~~powershell
curl.exe --noproxy "*" http://127.0.0.1:8080/health
nvidia-smi
~~~

> 验收用例　输入「仓库有12箱水，每箱24瓶，送出36瓶。请写出算式和答案。」应得到 12 × 24 − 36 = 252 瓶。既要看到网页，也要确认能生成答案。

### 本机实测记录

本机首次加载约 19 秒。库存题输入 50 tokens，处理约 7.29 秒，生成 69 tokens 用时约 3.83 秒，共约 11.12 秒。正确返回 252 瓶。另一次启动的详细日志显示 CUDA 模型缓冲约 9208 MiB，第二片的 13428 MiB 嵌入表已开启 lazy read。整卡使用约 10 GiB，含桌面和其他程序。速度会随提示、缓存和后台负载变化。

## 06 读懂参数，学会改配置

| 选项 | 作用及改法 |
| --- | --- |
| -m / --alias | 只传第一片路径。别名 qwen4-local 供接口调用，加载器自动查找第二片。 |
| --host / --port | 仅监听本机 127.0.0.1 的 8080 端口。服务没有密码，不要改成对外监听。--offline 限制引擎联网取模型。--cors-origins localhost 限制跨域网页访问。-lv 4 用来观察详细加载日志。 |
| --load-mode mmap<br>--lazy-mode on | 把文件映射到内存，按需读嵌入表。不要拔掉模型所在的硬盘。 |
| GPU | --fit on 自动分配 CPU 和 GPU 权重，--fit-target 1536 尝试给显卡预留 1536 MiB。日志即使显示 42/42 层卸载，仍有部分专家权重在 CPU 上。显存紧张可以试 2048。 |
| -c 4096 / -np 1 | 上下文窗口 4096，单路请求。遇到长文先分段，确认资源足够再扩大窗口。 |
| -t 12 / -tb 16 | 生成和处理输入时分别使用的 CPU 线程数。可试 8、12、16，分别记下速度。 |
| -b 256 / -ub 128 | 输入批次及物理微批次。显存紧张可试 128 和 64。-fa on 启用 Flash Attention。 |
| --jinja / --reasoning off | 应用模型自带聊天模板，默认关闭思考模式。--no-warmup 跳过预热，首问可能更慢。 |

### 实操　把窗口改成 8192

1. 停止模型，复制 local.ps1 为 local-backup.ps1。
2. 用记事本打开 local.ps1，在 $launch 那一行把 -c 4096 改为 -c 8192，保留原编码并保存。
3. 重新启动，用 02 和 03 对照显存与速度。若卡顿或加载失败，停止并恢复备份。每次只改一个变量。

## 07 按现象排查

| 遇到什么 | 按顺序检查 |
| --- | --- |
| 网页打不开 | 先运行 02。若服务未运行，双击 01。若健康检查返回 503，等待加载。健康检查正常但网页不通，检查浏览器代理是否放行 127.0.0.1。 |
| 端口被占用 | 运行下方端口命令，按 PID 在任务管理器确认进程。不要直接终止未知程序。可将 local.ps1 的 $port 改为 8081，网页及 API 也要用新端口。 |
| 缺少 DLL | 核对两个压缩包是否解压到同一目录。缺少 VCRUNTIME 时使用微软官方 x64 Visual C++ 运行库，不要单独下载未知 DLL。 |
| 找不到第二片 | 核对两个文件的前缀、数字、扩展名和版本。只有第一片不能正常运行。 |
| 显存不足 | 关闭其他显存占用，先降到 -c 2048，再调小批次。必要时减少 GPU 层数或提高自动分配的预留量。 |
| 磁盘一直忙 | 首次读盘正常。若持续满载，查看可用内存，关闭大型程序，确认启用了 lazy-mode，避免开两份服务。 |
| 脚本被拦截 | 直接用第 5 节的命令运行。六个入口只在各自 PowerShell 进程中使用 RemoteSigned，不需要永久修改系统策略。 |

~~~powershell
Get-NetTCPConnection -LocalPort 8080 -State Listen
Get-Content E:\AI\Qwen4\server.log -Tail 40
~~~

日志由启动器生成。手动启动时直接读命令窗口的输出。升级推理程序时解压到新目录，保留旧目录，测试成功后再改 local.ps1 中的 $exe。

[本版参数与 API 文档](https://github.com/ggml-org/llama.cpp/blob/b13545/tools/server/README.md) · [模型发布说明](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF)

## 08 图文模式与纯文本切换

双击「05-启动图文.cmd」，等待模型就绪。它会替换空闲的纯文本服务。打开 [本机聊天页](http://127.0.0.1:8080/)，刷新并新建对话，通过输入框旁的附件按钮添加一张 PNG 或 JPEG，输入问题后发送。回到文字模式时双击「01-启动聊天.cmd」。两个入口共用端口和模型，不要同时双击。先保存正在编辑的内容，等回答结束再切换。

用「02-查看状态」确认当前模式。「06-测试识图」会把同目录的 vision-test.png 发给本机模型并显示对照答案。「04-停止模型」对两种模式都有效。图片识别不能用来直接生成新图片。

### 换电脑后怎样补上视觉功能

从 [AtomicChat 的 F16 文件页](https://huggingface.co/AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF/blob/main/mmproj-Qwen4-35B-A3B-F16.gguf)下载 899,283,104 字节的视觉模块，和两个 GGUF 分片放在一起。只要这一个视觉文件。检查下列哈希。

~~~powershell
Get-FileHash 'E:\AI\Models\Qwen4-35B-Uncensored\mmproj-Qwen4-35B-A3B-F16.gguf' | Format-List Hash
~~~

~~~text
2cbab98319622627295d8bc182e79e504e5417c868633119fe1c0037561f1855
~~~

### 手动启动图文模式

停止旧服务后整段复制到 PowerShell。纯文本手动命令见第 5 节。要保持命令窗口打开。

~~~powershell
Set-Location E:\AI\llama-b13545
$model='E:\AI\Models\Qwen4-35B-Uncensored\Qwen4-35B-A3B-Uncensored-AD-Q4_K_M-00001-of-00002.gguf'
.\llama-server.exe -m $model --alias qwen4-local --host 127.0.0.1 --port 8080 --offline --cors-origins localhost -lv 4 --load-mode mmap --lazy-mode on --fit on --fit-target 2304 -c 4096 -np 1 -t 12 -tb 16 -b 256 -ub 128 -fa on --jinja --reasoning off --no-warmup --mmproj E:\AI\Models\Qwen4-35B-Uncensored\mmproj-Qwen4-35B-A3B-F16.gguf --image-max-tokens 1024
~~~

用下列命令查看能力，vision 为 true 才是图文模式。若图标没出现，先刷新页面并新建对话。显存不足时可在图文命令末尾追加 --no-mmproj-offload，改用 CPU 运行视觉模块。输入大图前可以裁掉无关区域。

~~~powershell
curl.exe --noproxy "*" http://127.0.0.1:8080/props | ConvertFrom-Json | Select-Object -ExpandProperty modalities
~~~
