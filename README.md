# Agent课设--产品问答

Atlas 是一个在 Windows 本地运行的产品手册问答智能体，支持多轮追问、原页查看和离线检索。

## 从 GitHub 下载后首次使用

1. 下载仓库 ZIP 并解压，或使用 Git 克隆。建议使用 Windows 10/11 x64、支持 Vulkan 的显卡和至少 10 GB 可用磁盘空间。
2. 把有权使用的 PDF 放进同一文件夹。双击 **import.cmd**，选择直接存放 PDF 的目录。工具只读取当前层，不扫描子目录。也可以在 PowerShell 执行 `.\import.cmd "D:\我的手册"`。
3. 首次安装联网下载嵌入式 Python、依赖、llama.cpp、中文 BGE 和 Qwen3-4B 权重，需访问 Python.org、PyPI、GitHub 和 ModelScope。权重约 2.5 GB。安装和建库需要时间，请保持窗口打开。PDF 和问题均在本机处理。
4. 建库成功后浏览器自动打开。对于自带的其他型号，优先用下拉框指定手册。以后双击 **start.cmd** 即可离线启动。

公开仓库只含代码、配置、文档和测试摘要。原始手册、索引、完整问答记录与含资料的打包文件保留在本地。下文中的 16 册和测试数字对应课程基线。导入会合并现有手册，同名不同内容时会停止并提示改名。旧库备份保存在 .build，导入失败时可用 start.cmd 重新启动原库。

[架构与流程](docs/架构与流程.md) · [课程报告与中期稿](docs/reports) · [测试摘要](docs/测试摘要.json)

## 项目概览

本项目对应《基于产品文档的大模型智能体设计与实现》。直接使用课程原始 PPTX 和 16 份 PDF，独立建库和运行。本机推理不依赖外部 API、密钥或在线搜索。模型、索引和服务均在本机，在线阶段只需要浏览器访问回环地址。

**直接运行**　双击 start.cmd　·　**发给别人**　双击 pack.cmd　·　**释放显存**　双击 stop.cmd

[五张 Mermaid 架构与流程图](docs/架构与流程.md)　|　[离线图册](docs/架构图册.html)　|　[使用说明书](docs/用户使用说明书.docx)　|　[实测记录](docs/测试摘要.json)

## 1　现在就用

1. 在 Windows x64 上双击 **start.cmd**。脚本进入项目目录，检查服务状态，按需启动模型和网页服务，随后打开 [本机问答页](http://127.0.0.1:18766/)。已运行时可以直接访问。初次加载请等待模型就绪。
2. 左上方选择产品，也可使用自动识别。问界 M9 有两册，自动模式输入型号可同时查两册。特定型号名称、现象和报错原文有助于检索。手动选择优先于文本里的型号。
3. Enter 发送，Shift + Enter 换行。每次最多 500 字。回答结束后可省略型号继续追问。切换产品时优先新建会话，或切回自动识别并明确写出新型号。
4. 点击正文引用或页码标签查看候选，滚动原文区域。左侧是从原始 PDF 渲染的整页图，点击打开，再点击放大。Esc 关闭。页码从文件第一页算起，可能与印刷页号不同。检索过程可展开查看改写、扩展和复核信息。
5. 历史保存在当前浏览器的 localStorage，包含问题、答案与候选段落。不同浏览器、主机名和端口各自独立。可删除会话。关闭网页不会退出后台服务。双击 **stop.cmd** 释放模型显存。

![实际问答截图](docs/assets/chat.png)

## 2　移交和提交

**本地导入后分享**　双击 pack.cmd，完成后将 delivery/Atlas-完整离线版.zip 发送给对方。收件人解压到空文件夹，双击 start.cmd。全部依赖、手册和索引已放入包内，无须管理员权限安装 Python、Node 或模型客户端。目标环境为 Windows x64，实测 NVIDIA RTX 4060 Laptop 8 GB 和 Vulkan 驱动，建议预留 8 GB 磁盘。不同机器兼容性需要另测。

**只更新代码**　若接收方已有匹配的资源包，在 PowerShell 执行 .\pack.cmd source。对方先停服，将源码包与资源包解压至同一空目录，确认 runtime、models、vulkan、data 与 start.cmd 同级。仅更改代码时也能直接更新已安装的同版本目录，先备份自定义配置。新增手册或更换模型时请发完整包。

**交付清单**　运行所需文件与个人课程报告分开管理。公开的报告初稿在 docs/reports，本机生成稿在 delivery。源码包中包含手册原文摘录、说明书和分工表，发送前确认允许分享。压缩包不含本机浏览器历史、日志、缓存或 .build。校验文件为 delivery/SHA256SUMS.txt，可用 Get-FileHash 对照。


| 路径 | 用途 |
| --- | --- |
| delivery/Atlas-完整离线版.zip | 可独立运行，优先发送这个文件 |
| delivery/小组成员姓名_中期报告.docx | 一组一份，回顾性补写稿，含分工登记 |
| delivery/个人姓名_学号.docx | 个人报告，需由本人补齐姓名、学号、个人工作和体会 |
| delivery/小组成员姓名_源码与说明书.zip | 组内提交包，含源码、索引、逐页文本、测试证据、说明书、分工表 |
| delivery/Atlas-离线资源.zip | 约 3.33 GB 的单独运行资源，含运行时、权重、引擎、16 份 PDF 副本 |
| docs/用户使用说明书.docx | 带截图的操作指南 |
| docs/组员分工.md | 按实填写并同步到中期文档 |
| docs/资源清单.json | 原件副本、模型、索引及推理程序的 SHA-256 |

课件第 17 页给出的中期截止日为 2026-11-30，个人报告、源码与使用说明书截止日及现场验收为 2027-01-06。中期稿按 12 月 14 日工程状态回顾。未代填成员身份、历史进度或个人贡献，未向邮箱发送文件。提交时中期文件改为“成员甲_成员乙.docx”，个人文档改为“姓名_学号.docx”，源码压缩包改为“成员甲_成员乙.zip”。课件用 RAR 举例，此处使用 ZIP。修改说明书或分工后执行下方打包命令更新源码包，再改名。离线包较大，可在演示机本地携带。课程资料仅用于获准的教学场景，不宜公开上传。

## 3　工程结构

~~~text
Atlas/
├─ import.cmd、start.cmd、stop.cmd、pack.cmd   用户入口
├─ atlas/                         Python 应用
│  ├─ api.py                      HTTP 接口与原页渲染
│  ├─ settings.py、catalog.py      配置加载与产品解析
│  ├─ inference.py                本地模型 HTTP 适配器
│  ├─ agent/                      编排、证据选择、提示词、答案复核
│  └─ knowledge/                  PDF 抽取、编码、索引和混合检索
├─ config/                        settings.json 和 products.json
├─ web/                           网页结构、样式、交互
├─ scripts/                       进程管理、打包、图册与报告生成
├─ tests/                         单元测试、检索用例、浏览器与 API 回放
├─ docs/                          架构、说明书、截图、测试记录和资源校验值
├─ data/                          books、pages.jsonl、chunks.json、manual.faiss
├─ models/、runtime/、vulkan/      可独立分发的本机依赖
├─ var/                           运行时创建的日志与进程号
└─ delivery/                      发布产物
~~~

从 atlas/api.py 的 do_POST 进入 atlas/agent/workflow.py 的 answer。打开 [编排层图](docs/架构与流程.md) 对照流程。运行配置位于 config/settings.json，两个启动端口、显卡卸载层数、上下文大小、候选数和阈值修改后都要先停服再启动。模型文件应保存在 models 下，适配新的模型还要检查 inference.py 的聊天模板。历史留存上限按 history_limit 传递给网页，默认三轮。

开发目录 .build 仅存放本地构建缓存、重构前源码备份、工具与渲染预览，不会被引入应用。Python 以包名启动，使用内置运行时执行命令时请位于项目根目录。

## 4　离线处理

16 册共 1,242 页，94 页运行 OCR 候选识别，最终 1,240 页有文字。另两页是联想手册第 2、3 页，渲染检查为全白。美的、宇树整册依赖 OCR，OPPO 混合页也做补充。每个候选保留原文件标识、物理页码、可用书签、正文和 OCR 处理标记。OCR 标记表示执行了识别，未必选用 OCR 输出。文件名已有的版本标识会保留，不能从名字推断的版本可核对文件哈希。

每页单独分段，优先在 290 至 425 字区间靠后的标点或换行处截断，连续段落重叠 70 字，允许短页及短尾段。共 2,671 个片段。BGE-small-zh-v1.5 的 ONNX 量化版本对文档与查询使用同一分词器及编码器。上限 512 tokens，取 CLS，L2 归一化，写入 512 维 FAISS IndexFlatIP。向量和元数据下标一致，重建时必须成对替换。

## 5　在线决策

1. 手选产品 → 型号与别名 → 上轮产品 → 全库候选判别。型号别名是产品路由元数据。问题、示例及测试答案没有被写入检索索引。相同品牌多个型号或无范围且候选难分时可要求澄清。
2. 浏览器最多回传三轮，服务端裁剪历史文本。Qwen 将相关追问写成独立问题，保留最新条件。用户原句仍用于最终回答。
3. 在已选手册中去掉重复型号。语义内积加 0.58 倍词项得分，疑似目录减 0.17。词项来自双字符和英文数字串，带逆文档频率和词频饱和处理。得分可以超过 1，不能解释成置信概率。
4. 短问题或最高分低于 0.72 时，模型生成同义检索词。合并两组前 12 名，扩展结果乘 0.85，两组都命中加 0.05。取最多六段，每页至多两段。
5. llama.cpp 的本机 completion 接口接收 Qwen 对话模板、历史和证据。关闭长思考输出，温度 0.1，回答上限 720 tokens。对无效引用、部分带单位数字、超出范围的重置建议做检查。局部重置缺少明确动作时可回退到原句。这里的规则是通用约束，不能保证每一句都被原文支持。
6. 点击图片时按片段编号查书名与页码，以 PyMuPDF 生成最长边约 1,800 像素的 JPEG。浏览器不直接传文件路径。页面图含操作插图和上下文，尚未实现图中局部高亮。

## 6　接口与复现

本地服务仅监听 127.0.0.1。不提供公网鉴权，勿转发端口。模型端口 18765 提供 /health 和 /completion。应用端口 18766 提供以下接口。

| 方法与路径 | 输入与返回 |
| --- | --- |
| GET /api/status | ready、books、chunks |
| POST /api/chat | JSON 包含 q，可选 book 和 history。返回 answer、book、refs、trace |
| GET /page/片段编号 | 取 refs 中的 id，返回 JPEG |

在 Atlas 目录打开 PowerShell，可按下列方式发问。

~~~powershell
$uri = 'http://127.0.0.1:18766/api/chat'
$body = @{q='华为 WATCH GT4 怎么查看睡眠数据？'} | ConvertTo-Json
$a = Invoke-RestMethod $uri -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
$a.answer
$history = @(@{q='华为 WATCH GT4 怎么查看睡眠数据？';answer=$a.answer;book=$a.book})
$next = @{q='在手机上呢？';history=$history} | ConvertTo-Json -Depth 5
(Invoke-RestMethod $uri -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($next))).answer
~~~

### 增加或替换手册

1. 先停止服务，备份 data 和 config。将具有可读文件名的 PDF 放进 data/books。抽取器只读这一目录，不扫描上级目录。
2. 在 config/products.json 以 PDF 文件名去掉扩展名为键添加记录。pattern 是对去空格、标点且小写化的查询做匹配的正则表达式。group 相同表示自动模式追问时可跨这几册查找。fallback 可选。未配置的手册仍可用下拉框选择。删除手册时同步清理配置和测试主题。
3. 为 tests/fixtures/topics.json 加入对应的测试问题和目标词。按顺序重新抽取、建库、执行测试。请勿只替换 FAISS 或 chunks.json 其中一个文件。
4. 浏览器旧会话保留旧片段编号。重新建库后新建会话，以免旧图片关联发生变化。修改手册后重新生成完整包，资源哈希随打包更新。

~~~powershell
.\stop.cmd
.\runtime\python.exe -X utf8 -m atlas.knowledge.extract
.\runtime\python.exe -X utf8 -m atlas.knowledge.index
.\start.cmd
~~~

## 7　测试和打包

单元测试不需要启动推理服务。检索诊断需要本地索引和 BGE。对话回放和逐册测试需要先启动服务，输出会刷新 docs/evidence 下的对应 JSON。浏览器测试会刷新 docs/assets 中的截图。

~~~powershell
.\runtime\python.exe -X utf8 -m unittest discover -s tests
.\runtime\python.exe -X utf8 -m tests.evaluate
.\runtime\python.exe -X utf8 -m tests.verify
.\runtime\python.exe -X utf8 -m tests.sample_all
.\pack.cmd             # 完整离线包
.\pack.cmd source      # 源码及说明书
.\pack.cmd resources   # 离线资源
.\pack.cmd all         # 全部三种包
~~~

- retrieval.json 来自每册一个固定主题的检索诊断。Top-1 为 14/16，Top-3 与 Top-6 均为 16/16。这里只检测目标词出现，不是答案正确率。
- results.json 保存十次真实 HTTP 请求的输出、对应片段和耗时。九次带证据，含首张页图下载的中位数 2.75 秒，另一次模糊输入进入澄清。测试覆盖配网后的连续追问、反向操作、图片手册、无依据数值等。未对任意问题作准确率承诺。
- samples.json 记录按产品逐册提问的输出，程序断言答案非空且候选都在指定产品范围。内容仍需人工审查。
- 维护图册或复测浏览器时，安装 Chrome 与 Node.js，在根目录运行 npm install。执行 npm run diagram 从 Markdown 重新生成离线图册，npm run test:browser 检查页面、问答、放大、刷新和会话。普通用户无须安装这些开发工具。
- 执行 .\runtime\python.exe -X utf8 -m scripts.reports 会用截图和实测结果覆盖同名报告初稿，先另存已填写的 Word 文档。课程统计是本次基线，变更书单后应同步修改报告文字。
- 打包前检查书单、片段数与索引数量。打包脚本以白名单收集文件，检验 ZIP 的 CRC 再替换同名压缩包。源码中新增目录、文件类型或需要额外交付的文件须更新 scripts/bundle.py 的收录规则。

## 8　依赖来源与故障定位

运行包使用 Python 3.11.9 Windows embedded，组件锁定见 requirements.txt。模型来自 [Qwen3-4B-GGUF](https://www.modelscope.cn/models/Qwen/Qwen3-4B-GGUF) 的 Q4_K_M 文件和 [Xenova 中文 BGE](https://www.modelscope.cn/models/Xenova/bge-small-zh-v1.5) 的 tokenizer.json、onnx/model_quantized.onnx。推理引擎为 [llama.cpp b6000](https://github.com/ggml-org/llama.cpp/releases/tag/b6000) Windows Vulkan x64。本机 CUDA 构建预热失败，最终运行及交付使用 Vulkan。

- 打不开网页时先检查 var/api.log、var/inference.log，确认两个端口没有其他应用占用。服务启动时模型加载可能需要几十秒。重复点击启动前先等当前脚本结束。
- 显存不足可关闭其他 GPU 应用，或在 config/settings.json 调低 gpu_layers，CPU 运行会更慢。本机仅验证 Vulkan 配置。
- 问题长时间无响应时检查模型健康状态。推理为串行请求，多窗口会排队。超长输入可能触及上下文限制。
- 查错产品时手选产品并新建会话。只出现标题、图标缺失、表格列错位或步骤不全时，点击原图核实。模型不会读取整本书后作答，跨页、跨册比较和连续省略条件仍可能遗漏。答案可能出现无依据补充或引用错位，涉及安全和清除数据的操作应回到原手册确认。
