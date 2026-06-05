import os
import sys
import json
import re
import subprocess
import streamlit as st
from jinja2 import Environment, FileSystemLoader

# 1. LaTeX 特殊字符转义函数
# 预编译正则，避免每次调用时重复编译
_LATEX_MAPPING = {
    '\\': r'\textbackslash{}',
    '&': r'\&', '%': r'\%', '$': r'\$', '#': r'\#',
    '_': r'\_', '{': r'\{', '}': r'\}',
    '~': r'\textasciitilde{}',
    '^': r'\textasciicircum{}',
    '<': r'\textless{}',
    '>': r'\textgreater{}',
}
_LATEX_ESCAPE_RE = re.compile(r'[' + re.escape(''.join(_LATEX_MAPPING.keys())) + r']')

def escape_latex(data):
    """递归转义 LaTeX 特殊字符，防止编译错误及命令注入"""
    if isinstance(data, dict):
        return {k: escape_latex(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [escape_latex(i) for i in data]
    elif isinstance(data, str):
        return _LATEX_ESCAPE_RE.sub(lambda match: _LATEX_MAPPING[match.group()], data)
    return data

# 设置网页标题
st.set_page_config(page_title="LaTeX 简历生成器", layout="centered")
st.title("✍️ 简历信息填写表单")
st.write("请在下方填写你的个人信息，系统将自动组装并生成标准 LaTeX 简历 PDF。")

# 0. 加载上次保存的数据（如果存在），用于预设表单默认值
_last_data = {}
if os.path.exists("data.json"):
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            _last_data = json.load(f)
    except Exception:
        _last_data = {}
_h = _last_data.get("heading", {})
_edu = _last_data.get("education", [])
_exp = _last_data.get("experience", [])
_proj = _last_data.get("projects", [])
_skills = _last_data.get("skills", {})

# --- 表单输入区域 ---

# 1. 个人基本信息
st.header("1. 个人基本信息")
col1, col2 = st.columns(2)
with col1:
    name = st.text_input("姓名", _h.get("name", "Sourabh Bajaj"))
    email = st.text_input("电子邮箱", _h.get("email", "sourabh@sourabhbajaj.com"))
with col2:
    website = st.text_input("个人网站 / GitHub", _h.get("website", "https://sourabhbajaj.com/"))
    mobile = st.text_input("联系电话", _h.get("mobile", "+1-123-456-7890"))

# 2. 教育背景
st.header("2. 教育背景")
_edu_default_count = max(len(_edu), 1)
edu_count = st.number_input("教育经历数量", min_value=1, max_value=5, value=_edu_default_count, step=1)
education = []
for i in range(int(edu_count)):
    _e = _edu[i] if i < len(_edu) else {}
    with st.expander(f"教育经历 #{i+1}", expanded=True):
        inst = st.text_input(f"学校/机构名称", key=f"inst_{i}",
            value=_e.get("institution", "Georgia Institute of Technology" if i==0 else ""))
        loc = st.text_input(f"所在地 (如: 北京, 纽约)", key=f"edu_loc_{i}",
            value=_e.get("location", "Atlanta, GA" if i==0 else ""))
        deg = st.text_input(f"学位与专业 (及 GPA)", key=f"deg_{i}",
            value=_e.get("degree", "Master of Science in Computer Science; GPA: 4.00" if i==0 else ""))
        date = st.text_input(f"时间段 (如: Aug 2012 -- Dec 2013)", key=f"edu_date_{i}",
            value=_e.get("date", "Aug 2012 -- Dec 2013" if i==0 else ""))
        education.append({"institution": inst, "location": loc, "degree": deg, "date": date})

# 3. 工作经历
st.header("3. 工作/实习经历")
_exp_default_count = max(len(_exp), 1)
exp_count = st.number_input("经历数量", min_value=1, max_value=10, value=_exp_default_count, step=1)
st.caption("⚠️ 如果减少数量，超出部分的填写数据将在下次生成时丢弃。")
experience = []
for i in range(int(exp_count)):
    _x = _exp[i] if i < len(_exp) else {}
    _xi = _x.get("items_list", [])
    with st.expander(f"工作/实习经历 #{i+1}", expanded=True):
        comp = st.text_input(f"公司/组织名称", key=f"comp_{i}",
            value=_x.get("company", "Google" if i==0 else ""))
        loc = st.text_input(f"工作地点", key=f"exp_loc_{i}",
            value=_x.get("location", "Mountain View, CA" if i==0 else ""))
        pos = st.text_input(f"职位名称", key=f"pos_{i}",
            value=_x.get("position", "Software Engineer" if i==0 else ""))
        date = st.text_input(f"时间段", key=f"exp_date_{i}",
            value=_x.get("date", "Oct 2016 -- Present" if i==0 else ""))

        # 工作要点 (Bullets)
        items = []
        _default_item_count = max(len(_xi), 1) if _xi else 2
        item_count = st.number_input(f"该段经历的工作要点数量", min_value=1, max_value=5,
            value=_default_item_count, step=1, key=f"item_count_{i}")
        for j in range(int(item_count)):
            _xi_j = _xi[j] if j < len(_xi) else {}
            col_t, col_d = st.columns([1, 3])
            with col_t:
                topic = st.text_input(f"核心词 #{j+1}", key=f"topic_{i}_{j}",
                    value=_xi_j.get("topic", "TensorFlow" if j==0 and i==0 else "Apache Beam"))
            with col_d:
                desc = st.text_area(f"具体描述 #{j+1}", key=f"desc_{i}_{j}",
                    value=_xi_j.get("description", "Worked on APIs and performance." if j==0 and i==0 else "Unified model for batch processing."))
            items.append({"topic": topic, "description": desc})

        experience.append({"company": comp, "location": loc, "position": pos, "date": date, "items_list": items})

# 4. 项目经历
st.header("4. 项目经历")
_proj_default_count = max(len(_proj), 0)
proj_count = st.number_input("项目数量", min_value=0, max_value=10, value=_proj_default_count, step=1)
st.caption("⚠️ 如果减少数量，超出部分的填写数据将在下次生成时丢弃。")
projects = []
for i in range(int(proj_count)):
    _p = _proj[i] if i < len(_proj) else {}
    _pi = _p.get("items_list", [])
    _has_items = bool(_pi)
    with st.expander(f"项目 #{i+1}", expanded=True):
        p_name = st.text_input(f"项目名称", key=f"p_name_{i}",
            value=_p.get("name", "QuantSoftware Toolkit" if i==0 else ""))

        # 项目格式选择
        _default_format_idx = 0 if not _has_items else 1
        proj_format = st.radio(
            f"项目 #{i+1} 格式选择",
            ["简单格式（仅描述）", "详细格式（核心词+描述）"],
            index=_default_format_idx,
            key=f"proj_format_{i}",
            horizontal=True
        )

        if proj_format == "简单格式（仅描述）":
            # 简单格式：只有项目名和描述
            p_desc = st.text_area(f"项目描述", key=f"p_desc_{i}",
                value=_p.get("description", "Open source Python library for financial data analysis." if i==0 else ""))
            projects.append({"name": p_name, "description": p_desc, "items_list": []})
        else:
            # 详细格式：项目名 + 多个核心词和具体描述
            p_desc_summary = st.text_area(f"项目简介", key=f"p_desc_summary_{i}",
                value=_p.get("description", "Open source Python library for financial data analysis." if i==0 else ""), height=60)

            # 项目要点 (类似工作经历的格式)
            proj_items = []
            _default_proj_item_count = max(len(_pi), 1) if _pi else (2 if i==0 else 1)
            proj_item_count = st.number_input(f"项目 #{i+1} 的要点数量", min_value=1, max_value=5,
                value=_default_proj_item_count, step=1, key=f"proj_item_count_{i}")
            for j in range(int(proj_item_count)):
                _pi_j = _pi[j] if j < len(_pi) else {}
                col_t, col_d = st.columns([1, 3])
                with col_t:
                    item_topic = st.text_input(f"技术/特性 #{j+1}", key=f"proj_topic_{i}_{j}",
                        value=_pi_j.get("topic", "Python" if j==0 and i==0 else ""))
                with col_d:
                    item_desc = st.text_area(f"详细说明 #{j+1}", key=f"proj_item_desc_{i}_{j}",
                        value=_pi_j.get("description", "Used for data analysis and backtesting." if j==0 and i==0 else ""), height=50)
                proj_items.append({"topic": item_topic, "description": item_desc})

            projects.append({"name": p_name, "description": p_desc_summary, "items_list": proj_items})

# 5. 专业技能
st.header("5. 专业技能")
languages = st.text_input("编程语言 (逗号隔开)",
    _skills.get("languages", "Scala, Python, JavaScript, C++, SQL, Java"))
technologies = st.text_input("技术工具/框架 (逗号隔开)",
    _skills.get("technologies", "AWS, Play, React, Kafka, GCE"))
skills = {"languages": languages, "technologies": technologies}

st.markdown("---")

# --- 核心处理逻辑 ---
if st.button("🚀 开始生成简历 PDF", type="primary"):
    # 0. 表单验证：检查必填字段
    errors = []
    if not name.strip():
        errors.append("⚠️ 姓名不能为空")
    if not email.strip():
        errors.append("⚠️ 电子邮箱不能为空")
    if errors:
        for err in errors:
            st.error(err)
        st.stop()

    # 1. 组装结构化数据
    # 技能字符串按逗号分割并去除空白
    _languages = [s.strip() for s in languages.split(',') if s.strip()]
    _technologies = [s.strip() for s in technologies.split(',') if s.strip()]
    form_data = {
        "heading": {"name": name, "email": email, "website": website, "mobile": mobile},
        "education": education,
        "experience": experience,
        "projects": projects,
        "skills": {"languages": ', '.join(_languages), "technologies": ', '.join(_technologies)}
    }

    # 2. 自动在本地持久化保存一份 data.json
    try:
        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(form_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.warning(f"⚠️ 保存 data.json 失败: {e}")

    # 3. 数据清洗转义
    clean_data = escape_latex(form_data)

    # 4. 初始化 Jinja2 渲染
    env = Environment(
        block_start_string='((*', block_end_string='*))',
        variable_start_string='<<', variable_end_string='>>',
        comment_start_string='((=', comment_end_string='=))',
        loader=FileSystemLoader('.')
    )

    try:
        template = env.get_template('template.tex')
        rendered_tex = template.render(**clean_data)
    except Exception as e:
        st.error(f"模板渲染失败: {e}")
        st.stop()

    # 5. 写入临时 LaTeX 文件
    temp_tex_path = 'temp_resume.tex'
    with open(temp_tex_path, 'w', encoding='utf-8') as f:
        f.write(rendered_tex)

    # 6. 调用 pdflatex 编译为 PDF
    compiled = False
    compilation_log = None
    with st.spinner("正在用 pdflatex 编译 PDF，请稍候..."):
        try:
            # 查找 pdflatex 路径
            pdflatex_cmd = 'pdflatex'
            # 仅在 Windows 上查找常见自定义安装路径
            if sys.platform == 'win32':
                possible_paths = [
                    r'D:\MikTex\miktex\bin\x64\pdflatex.exe',
                    r'C:\Program Files\MiKTeX\miktex\bin\x64\pdflatex.exe',
                    r'C:\texlive\2025\bin\windows\pdflatex.exe',
                ]
                for p in possible_paths:
                    if os.path.exists(p):
                        pdflatex_cmd = p
                        break

            result = subprocess.run(
                [pdflatex_cmd, '-interaction=nonstopmode', '-jobname=temp_resume', temp_tex_path],
                capture_output=True,
                text=True,
                timeout=300
            )
            compilation_log = result.stderr or result.stdout

            # 检查 PDF 是否成功生成
            if os.path.exists('temp_resume.pdf') and os.path.getsize('temp_resume.pdf') > 1000:
                # 删除已存在的 resume.pdf（Windows 不允许直接覆盖）
                if os.path.exists('resume.pdf'):
                    os.remove('resume.pdf')
                os.rename('temp_resume.pdf', 'resume.pdf')
                compiled = True
            else:
                st.error("❌ PDF 编译失败，生成的文件无效")

        except FileNotFoundError:
            st.error("❌ 未找到 pdflatex 命令。请安装 LaTeX 环境：\nWindows: 安装 MiKTeX (https://miktex.org/) 或 TeX Live (https://www.tug.org/texlive/)\nmacOS: brew install mactex-basic\nLinux: sudo apt-get install texlive")
        except subprocess.TimeoutExpired:
            st.error("❌ LaTeX 编译超时（超过 300 秒）")
        except Exception as e:
            st.error(f"❌ 编译过程出错：{str(e)}")

        # 无论成功还是失败，都展示 pdflatex 的编译日志
        if compilation_log:
            with st.expander("📄 查看 pdflatex 编译日志", expanded=False):
                st.text(compilation_log.strip())

    # 7. 清理编译碎片文件
    for ext in ['.tex', '.log', '.aux', '.out', '.toc', '.lof', '.lot', '.bak']:
        temp_file = f"temp_resume{ext}"
        if os.path.exists(temp_file):
            os.remove(temp_file)

    # 8. 结果反馈
    if compiled and os.path.exists('resume.pdf'):
        st.success("🎉 简历 PDF 生成成功！")
        # 提供前端直接下载按钮
        with open("resume.pdf", "rb") as pdf_file:
            st.download_button(
                label="📥 点击下载您的简历 PDF",
                data=pdf_file,
                file_name="my_resume.pdf",
                mime="application/pdf"
            )
    else:
        st.error("❌ 编译失败。请检查本地是否正确安装了 LaTeX，并查看上方编译日志。")
