"""从实测数据及截图生成可编辑的课程文档。"""

import json
import statistics
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

Path("delivery").mkdir(exist_ok=True)
results = Path("docs/evidence/results.json")
logs = (
    json.loads(results.read_text("utf8"))
    if results.exists()
    else json.loads(Path("docs/测试摘要.json").read_text("utf8"))["results"]
)
times = [x["seconds"] for x in logs if x["refs"]]


def start(title, meta):
    global d
    d = Document()
    for name, size in [("Normal", 12), ("Heading 1", 17), ("Heading 2", 14)]:
        s = d.styles[name]
        s.font.name = "Times New Roman"
        s.font.size = Pt(size)
        s.font.color.rgb = RGBColor.from_string("101D20")
        s.element.rPr.rFonts.set(
            qn("w:eastAsia"), "宋体" if name == "Normal" else "黑体"
        )
        s.paragraph_format.line_spacing = 1.15
        s.paragraph_format.space_after = Pt(6)
        s.paragraph_format.space_before = Pt(8 if name != "Normal" else 0)
    sec = d.sections[0]
    sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(1)
    sec.header.paragraphs[0].add_run(
        "ATLAS     /     2026 软件课程设计                                    产品手册问答系统"
    ).font.size = Pt(10)
    p = sec.footer.paragraphs[0]
    p.alignment = 2
    p.add_run("Atlas     /     ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    p._p.append(field)
    d.add_heading(title, 1)
    d.add_paragraph(meta)


def page(t):
    d.add_page_break()
    d.add_heading(t, 1)


def block(h, t):
    d.add_heading(h, 2)
    for p in t.split("\n"):
        d.add_paragraph(p)


def picture(file, label):
    d.add_picture(file, width=Inches(6.1))
    d.add_paragraph(label).runs[0].font.size = Pt(10)


def table(head, body):
    t = d.add_table(rows=0, cols=len(head))
    t.style = "Table Grid"
    for n, row in enumerate([head] + body):
        for cell, v in zip(t.add_row().cells, row):
            cell.text = str(v)
            r = cell.paragraphs[0].runs[0]
            r.font.size = Pt(10.5)
            r.bold = n == 0


def save(name):
    d.save(name + ".docx")


division = (
    "组员姓名与学号尚待填写。请按实际参与情况填写下表，同一人承担多项任务时可重复填写。"
)
assign = [
    ("资料与建库", "页面解析、OCR、索引核对", "待填写"),
    ("问答与服务", "检索、提示词、模型部署", "待填写"),
    ("界面与验收", "交互、测试、报告复核", "待填写"),
]
start(
    "产品手册问答系统中期报告",
    "小组成员　待填写　　　班级　待填写　　　补写日期　2026 年 12 月 14 日",
)
block(
    "项目目标",
    "用户可能只记得产品名称和遇到的现象。系统需要在指定产品范围内查找依据，结合最近的对话理解追问，再展示回答与可放大的手册原页。现场演示应能离线运行。",
)
block(
    "阶段成果与核查",
    "本稿按当前工程回顾阶段工作，未追溯认定原中期截止日的完成状态。已清点 16 份 PDF，确认文本、纯扫描与混合版式并存。对稀疏文本页补充 OCR 后，排除两张全白页，得到 1,240 个有内容的页面。\n原型使用同一个中文编码器处理问题与片段，检索结果保存书名、页码及段落。原图通过 PDF 物理页号回查，可用来核对图标和跨栏文本。",
)
block("分工登记", division)
table(["工作项", "具体职责", "实际成员"], assign)
block(
    "风险及后续安排",
    "优先验证同一品牌不同型号的误召回、简短追问的指代和扫描页数字识别。现场验收前另抽未参与开发的题目，逐条对照原页，并在演示设备上检查驱动、端口和离线启动。",
)
save("delivery/小组成员姓名_中期报告")
start(
    "基于产品手册的本地问答智能体",
    "个人课程设计报告　　姓名　待填写　　学号　待填写　　班级　待填写",
)
block(
    "摘要",
    "Atlas 面向 16 份中文产品手册，在 Windows 本机完成文档解析、语义检索、追问改写与回答生成。每条候选都可以回到原始 PDF，便于使用者核对操作图标和限制条件。在指定手册的 16 项检索测试中，全部主题词出现在前三条候选内。该结果不代表生成答案的准确率。",
)
block(
    "一、需求和架构",
    "使用者可以从产品列表选定手册，也可以直接提问。若上一轮已经指明产品，追问中通常只剩代词或动作。系统需要保留产品和对话，同时允许在自动模式下明确切换型号。\n离线流程生成可重复利用的向量索引。在线流程由浏览器、Python 服务和 llama.cpp 推理进程组成。浏览器只保存本机历史，服务端按请求读取最近三轮上下文。推理进程仅监听回环地址。",
)
table(
    ["层次", "输入", "输出"],
    [
        ("离线建库", "PDF 与书签", "逐页记录、片段、向量"),
        ("检索与规划", "问题、产品、历史", "检索词和排序证据"),
        ("推理与核查", "提示词、片段", "中文答案及引用"),
        ("交互", "答案、片段编号", "原页图像与会话记录"),
    ],
)
block(
    "设计取舍",
    "手册中的数值、错误代码和菜单名适合字面匹配，口语改述则更需要语义信息。两类信号联合排序，并在生成后保留多个候选供核验。采用轻量的显式条件分支，使检索路径和回退行为便于逐步调试。",
)
page("二、文档解析与向量检索")
block(
    "保留物理页码",
    "原目录中的中文文件名出现乱码。读取时尝试逆转字符集误解码，输出另存为中文副本。PyMuPDF 逐页抽取文本和书签，文件名保留已有型号与版本标识。没有明确版本信息的文件用来源哈希区分。\n1,242 页中有 94 页执行了 OCR 候选提取，文字较长的候选被保留。联想手册第 2、3 页为全白页。电饭煲和宇树手册的扫描内容通过 RapidOCR 进入同一检索流程。",
)
block(
    "片段边界与向量",
    "每页独立切分。在第 290 至 425 个字符间优先寻找标点或换行，下一段回退 70 字。短页直接保留，尾块允许更短，最终形成 2,671 条。独立切页有利于原图定位，代价是跨页流程可能不完整。\n使用中文 BGE 小模型的量化 ONNX 版本，取最后隐藏层首个位置的 512 维表示并进行 L2 归一化。FAISS IndexFlatIP 对全部片段计算内积，在单位向量上等于余弦相似度。向量序号与 JSON 下标一一对应。",
)
block(
    "排序与反馈",
    "先确定产品范围，再从问题中移除重复型号和常用疑问词。对连续双字符与英文数字串计算文档频率，罕见词权重更高，重复出现的影响逐步饱和。综合分数为内积加 0.58 倍字面得分，目录特征扣 0.17。分数不是概率。\n若最高分低于 0.72 或检索词很短，模型生成同义短语再次召回。合并结果时保留原始分数与折扣后扩展分数中的较高值，两路同时命中额外加 0.05。最多选取六段，每页至多两段。",
)
page("三、问答链路与交互")
block(
    "多轮状态和证据",
    "显式选择的手册优先。自动模式通过型号别名匹配产品，必要时利用上一轮的产品。模型把同主题的追问改写成独立检索句。系统将原问题、改写结果、历史与编号片段分开传入，提示模型避免使用常识补空，并在结论后标记片段序号。",
)
block(
    "本机推理",
    "运行 Qwen3-4B 的 Q4_K_M 权重，使用 Vulkan 后端及 8,192 个上下文词元。推理请求串行执行，限制显存占用。模型通过本机 HTTP 接口独立运行，网页展示检索过程和证据，不展示模型内部思维过程。",
)
picture(
    "docs/assets/chat.png",
    "图 1　实际网页中的扫描页查询。点击左侧缩略图可查看完整图文。",
)
block(
    "回退机制",
    "程序核查引用编号，并对部分数值单位和超出请求范围的重置动作作保守处理。当局部重置仅有建议而缺少明确动作时，优先展示检索原句。规则无法逐句证明答案成立，用户仍需核对相应原页。",
)
page("四、实测结果与误差分析")
block(
    "试验方法",
    f"在 RTX 4060 Laptop GPU 上运行 tests/verify.py，连续提交 10 次真实请求。9 次带证据的请求耗时中位数为 {statistics.median(times):.2f} 秒，范围为 {min(times):.2f} 至 {max(times):.2f} 秒，含首张页图下载。另一次模糊提问触发澄清。",
)
table(
    ["输入或追问", "实测表现", "复核重点"],
    [
        ("配网后问频段", "继承扫拖机器人型号", "频段与限制"),
        ("灵巧手自由度", "返回 7 个自由度", "扫描页数字"),
        ("美颜开启后问关闭", "改写保留美颜主题", "图标与菜单"),
        ("保修是否达到百年", "未找到数值依据", "避免编造年限"),
        ("怎么设置", "要求补充型号或功能", "避免随意选书"),
    ],
)
block(
    "从错误到改进",
    "初版检索把包含产品全名的柔光镜配件页放在美颜设置前。移除重复型号后，功能设置页进入前两位。另一轮生成曾混淆网络重置与整机重置，因此引入操作范围复核，并保留原句回退。\n另用 tests/evaluate.py 固定手册，每本选一个主题，以前 k 个片段是否含目标词计分。首位 14/16，前三位和前六位均为 16/16。这组检查能发现漏索引问题，但样本小，且词语出现不保证段落包含完整答案。",
)
block(
    "局限与后续工作",
    "扫描件多栏阅读顺序、非文字按键和跨页流程仍容易丢失。可建立独立人工标注集，记录正确页码、必要操作和禁止推断项，再比较重排序及相邻页拼接策略。个人承担部分与学习体会请由提交者据实补写。",
)
save("delivery/个人姓名_学号")
start(
    "Atlas 用户使用说明书", "适用环境　Windows x64　　版本　课程验收版　　2026 年 12 月"
)
block(
    "启动与选择产品",
    "本机打开 Atlas 文件夹，双击 start.cmd，等待浏览器显示模型在线。迁移到其他电脑时，双击 pack.cmd，发送 delivery 里的完整离线版 ZIP。收件人解压到空目录后双击 start.cmd。\n在顶部选择产品，或保留自动识别并直接输入型号。问界 M9 的两册分别涉及座舱操作和辅助驾驶，自动模式可检索两册。选择特定手册后仅在该册查找。",
)
picture("docs/assets/home.png", "图 1　首页与产品选择。示例按钮会提交真实请求。")
block(
    "提问和追问",
    "按 Enter 发送，Shift + Enter 换行。建议给出产品、现象和希望完成的动作。收到答案后可继续追问条件、参数或相反操作。切换到另一种产品时，建议新建会话并重新选择型号。",
)
page("核查答案与排查问题")
picture("docs/assets/chat.png", "图 2　引用序号、手册页码及原文片段。")
block(
    "如何检查依据",
    "点击正文序号或页码按钮切换证据，滚动阅读文字。点击左侧图片打开原页，再点图片放大或缩小，按 Esc 关闭。页码按 PDF 文件顺序计算，可能与纸面编号不同。\n扫描页可能出现错字或图标缺失。遇到关键参数、数据清除、车辆操作等情况，务必以原手册为准。没有找到依据时补充功能名、报错原文或准确型号。",
)
block(
    "会话、退出与故障",
    "历史保存在当前浏览器，使用左栏切换或删除。关闭网页后服务仍运行，双击 stop.cmd 释放显存。启动失败先查看 var/inference.log 和 var/api.log，检查端口 18765、18766 是否冲突以及显卡驱动是否支持 Vulkan。\n架构图册与分工登记见 docs 目录。姓名、学号和实际成员职责须由提交者核实。",
)
save("docs/用户使用说明书")
