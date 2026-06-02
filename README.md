# Jake's Resume 简历生成 (Streamlit 版)

本项目是一个基于 Streamlit 框架与 Jinja2 模板引擎的本地化简历生成工具。用户通过可视化 Web 界面输入结构化数据，系统将自动完成 LaTeX 特殊字符转义、模板渲染，并调用本地编译引擎输出标准的 PDF 简历。

---

## 功能特性

* **数据与排版分离**：排版样式由 `template.tex` 统一控制，数据通过前端表单动态注入，无需直接修改 LaTeX 源代码。
* **自动字符转义**：内置特殊字符清洗机制，自动处理 `&`、`%`、`$`、`#`、`_`、`{`、`}` 等 LaTeX 保留字符，防止编译中断。
* **本地数据持久化**：表单提交后，输入的结构化数据将自动以 JSON 格式备份至本地 `data.json`，便于后续复用或修改。
* **即时编译反馈**：通过 Python `subprocess` 模块调用本地环境的 `pdflatex` 进行实时编译，并直接在前端提供 PDF 下载。

---

## 环境准备

### 1. Python 环境
* Python 3.7 或更高版本。

### 2. LaTeX 编译工具
系统的核心编译依赖于命令行中的 `pdflatex` 程序。请根据操作系统安装对应的 TeX 发行版：
* **macOS**: 建议安装 MacTeX（可通过命令行 `brew install mactex-basic` 部署轻量版本）。
* **Windows**: 建议安装 TeX Live 或 MiKTeX，并确保其可执行文件路径已添加至系统环境变量 `PATH`。
* **Linux**: 安装 `texlive-latex-base` 及相关常用宏包。

---

## 安装与使用步骤

### 1. 克隆仓库与配置环境
克隆本项目至本地，并进入工作目录：
```bash
git clone <repository_url>
cd resume-generator
```
使用 pip 安装必需的 Python 依赖库：
```
pip install -r requirement.txt
```
### 2. 启动 Web 服务
在工作目录下执行以下命令启动 Streamlit 本地服务：
```
streamlit run app.py
```
程序启动后，系统将自动在默认浏览器中打开 http://localhost:8501 页面。

### 3. 数据填写与生成
- 在浏览器表单中依次填写个人基本信息、教育背景、工作经历、项目经历及专业技能。
- 点击页面底部 **🚀 开始生成简历 PDF 按钮**。
- 编译成功后，点击 **📥 点击下载您的简历 PDF** 即可导出生成的 **my-resume.pdf** 文件

---

## 项目文件结构

```
Resume-Generator
├── app.py          # Streamlit 应用程序主逻辑（包含 UI、数据清洗、编译控制）
├── template.tex    # LaTeX 简历排版模板（采用 Jinja2 自定义语法标记）
├── data.json       # 持久化存储的简历结构化数据（运行生成后自动生成/更新）
├── requirement.txt # 项目依赖项声明（Streamlit, Jinja2）
└── README.md       # 项目说明文档
```