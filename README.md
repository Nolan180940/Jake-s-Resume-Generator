# Jake's Resume Generator

A Streamlit web app that turns structured form input into a polished LaTeX-compiled PDF resume. Fill in your details, click generate, download the PDF — no LaTeX knowledge required.

> **Template credit**: The underlying LaTeX resume template is adapted from [Sourabh Bajaj's excellent open-source resume](https://github.com/sb2nov/resume), licensed under MIT.

## Features

- **WYSIWYG form** — Fill in sections (personal info, education, experience, projects, skills) through a browser UI. You never touch `.tex` files.
- **Automatic LaTeX escaping** — Characters like `&`, `%`, `$`, `#`, `_`, `{`, `}` are sanitized so compilation doesn't break.
- **Instant PDF generation** — Calls `pdflatex` on your machine and serves the output for download directly in the browser.
- **Local JSON persistence** — Your last submission is saved to `data.json`, so you can reopen the app and pick up where you left off.

## Prerequisites

| Dependency | Version | Notes |
|---|---|---|
| Python | ≥ 3.7 | |
| A TeX distribution | — | Must provide the `pdflatex` command on `PATH` |

### Installing a TeX distribution

- **Windows** — [MiKTeX](https://miktex.org/) or [TeX Live](https://tug.org/texlive/). Ensure the `bin` folder is in your `PATH`.
- **macOS** — `brew install --cask mactex` (full) or `brew install mactex-basic` (lightweight).
- **Linux** — `sudo apt install texlive-latex-base texlive-latex-extra` (Debian/Ubuntu) or the equivalent for your distro.

Verify the installation:
```bash
pdflatex --version
```

## Quick start

```bash
# 1. Clone and enter the project
git clone <repository-url>
cd Jake-s-Resume-Generator

# 2. Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate  # macOS / Linux

# 3. Install dependencies
pip install -r requirement.txt

# 4. Launch the app
streamlit run app.py
```

Open http://localhost:8501 in your browser, fill out the form, and click **Generate Resume PDF**.

## Project structure

```
Jake-s-Resume-Generator
├── app.py           # Streamlit UI, data sanitization, LaTeX compilation
├── template.tex     # Jinja2-templated LaTeX resume (adapted from Sourabh Bajaj)
├── data.json        # Auto-saved structured resume data (created/updated on generate)
├── resume.pdf       # Generated output PDF
├── requirement.txt  # Python dependencies (streamlit, jinja2)
└── README.md
```

## Customizing the template

Edit `template.tex` to change font, layout, section order, or styling. The file uses **Jinja2** delimiters for data injection:

- `<< variable >>` — inserts a value (e.g. `<< heading.name >>`)
- `((* for item in list *)) ... ((* endfor *))` — loops over lists

After editing, restart the Streamlit server to pick up the changes.

## Troubleshooting

| Symptom | Likely fix |
|---|---|
| `pdflatex: command not found` | Install a TeX distribution and add it to `PATH` |
| Compilation hangs or times out | Large resumes may need extra compile time; the timeout is set to 300 s in `app.py` |
| `! LaTeX Error: File 'xxx.sty' not found` | Install the missing LaTeX package via your TeX distribution's package manager |
| PDF download shows old data | Click **Generate Resume PDF** again before downloading |
| Special characters appear garbled | The auto-escape covers common cases; if you hit a new one, file an issue |

## License

This project is released under the MIT License. The original LaTeX template by [Sourabh Bajaj](https://github.com/sb2nov/resume) is also MIT-licensed.
