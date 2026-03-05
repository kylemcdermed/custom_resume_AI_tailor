# ── Cell 2: Imports & Config ──────────────────────────────────────────────────
import os, re, json, shutil, subprocess, tempfile, threading
from pathlib import Path
from datetime import datetime

import ipywidgets as widgets
from IPython.display import display, HTML, clear_output

# ── Output folder (change if needed) ─────────────────────────────────────────
OUTPUT_DIR = Path(r"S:\JobApplications")

# ── History file (saved in your home folder) ──────────────────────────────────
HISTORY_FILE = Path.home() / ".kyle_resume_history.json"

print("✅ Imports loaded successfully.")
print(f"📁 Output folder: {OUTPUT_DIR}")

# ===============================================================================================

# ===============================================================================================

# ── Cell 3: Base Resume (LaTeX) ───────────────────────────────────────────────
BASE_RESUME = r"""
\documentclass[a4paper,10pt]{article}
\usepackage[utf8]{inputenc}
\usepackage[margin=0.6in]{geometry}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{hyperref}
\usepackage{xcolor}

\setlength{\parskip}{2pt}
\setlength{\parindent}{0pt}
\setlist[itemize]{leftmargin=*, itemsep=2pt}
\titleformat{\section}{\large\bfseries}{}{0em}{}[\vspace{-0.3em}]
\titleformat{\subsection}{\bfseries}{}{0em}{}
\pagenumbering{gobble}

\newcommand{\contactInfo}{%
  \begin{center}
    {\Large\textbf{Kyle McDermed}}\\
    \vspace{0.1em}
    \begin{tabular}{c c c c}
      Chicago, USA &
      \href{mailto:kylemcdermed1@gmail.com}{kylemcdermed1@gmail.com} &
      +1 (708) 359-6844 &
      \href{https://www.linkedin.com/in/kyle-mcdermed-976a75223/}{LinkedIn} |
      \href{https://github.com/kylemcdermed}{GitHub}
    \end{tabular}
  \end{center}
  \vspace{0.2em}\hrule\vspace{0.3em}
}

\newcommand{\job}[4]{%
  \item[]
  \textbf{#1}\hfill #2\\
  \textit{#3}
  \vspace{2pt}
  \begin{itemize}[topsep=0pt, itemsep=1pt]
    #4
  \end{itemize}
  \vspace{12pt}
}

\begin{document}
\contactInfo

\begin{center}
\small
Software Engineer and quantitative trader with 3+ years of professional futures trading experience.
Developing and executing low-latency systematic trading strategies in C++, Python, and Rust.
\end{center}

\vspace{0.4em}

\section*{Skills}
\begin{itemize}
  \item \textbf{Languages:} C++, Python, Rust, SQL
  \item \textbf{Tools:} Git, Linux, Bash
  \item \textbf{Libraries:} Python (NumPy, pandas, scikit-learn), C++ (STL, Boost)
  \item \textbf{Trading \& Finance:} Systematic \& discretionary trading, market microstructure, quantitative modeling
\end{itemize}

\section*{Professional Experience}
\begin{description}[leftmargin=0pt,labelsep=0pt]

  \job
    {Junior Trader / Algorithmic Trading Intern}
    {November 2025 -- Present}
    {ARB Trading Group · Contract · Chicago, Illinois (Hybrid)}
    {
      \item Execute CME-listed futures strategies using firm capital under defined risk limits
      \item Design, implement, and optimize systematic trading strategies in C++
      \item Research and backtest strategies using Python (NumPy, pandas, ML libraries)
    }

  \job
    {Career Sabbatical / Independent Research}
    {2024 -- November 2025}
    {Chicago, USA}
    {
      \item Conducted full-time research and development in algorithmic trading and quantitative finance
      \item Designed and backtested systematic strategies using Python and C++
      \item Deepened expertise in market microstructure, execution, and risk management
    }

  \job
    {Software Engineer}
    {2023 -- 2024}
    {Entain Group PLC · Brussels, Belgium}
    {
      \item Engineered high-throughput OMS processing 10k+ concurrent transactions/sec with zero data loss
      \item Built real-time settlement engine enabling sub-second payouts for thousands of clients
      \item Collaborated with hardware engineers on custom circuits and Linux-based deployments
      \item Architected ISO8583-compliant ATM integration supporting real-time bank communications
    }

\end{description}

\section*{Education}
\textbf{BSc Computer Science}, Central Methodist University \hfill 2019--2021\\\\
\textbf{MSc Algorithmic Trading}, University of Essex, UK \hfill 2021--2022

\section*{Licenses \& Certifications}
\href{https://akunacapital.teachable.com/courses/837423/certificate}{\textbf{Akuna Capital Options 101 Certification}} --- Options fundamentals, Greeks, risk management\\\\
\href{https://ude.my/UC-6327d808-4dba-484a-a0dc-2a6e54995ca2}{\textbf{Python Machine Learning}} --- Feature engineering, supervised \& unsupervised learning\\\\
\href{https://forage-uploads-prod.s3.amazonaws.com/completion-certificates/Sj7temL583QAYpHXD/bWqaecPDbYAwSDqJy_Sj7temL583QAYpHXD_8sZaZi8FAGSo7z7vn_1755805799932_completion_certificate.pdf}{\textbf{J.P. Morgan Quantitative Research Program}} --- Pricing models, probability, dynamic programming\\\\
\href{https://skillbuilder.aws/1f274d2e-acbe-4453-9716-946c580f59e8}{\textbf{AWS SimuLearn: Networking}} --- VPCs, secure communication, MySQL\\\\
\href{https://portal.bloombergforeducation.com/certificates/tJhFxGz4dRFrudUGQFENJp54}{\textbf{Bloomberg Terminal Certification (BMC)}} --- Equities, FX, Fixed Income, Derivatives\\\\
\textbf{Market Regulation Certificate} --- CME Group

\section*{Trading \& Leadership Experience}
\begin{itemize}
  \item \textbf{Day Trader} --- 3+ years trading CME equity index futures with liquidity-driven execution
  \item \textbf{Quant Trader} --- Built and deployed systematic futures/equities strategies on QuantConnect
  \item \textbf{Division I / Professional Athlete} --- Selected to compete internationally
\end{itemize}

\end{document}
""".strip()

print("✅ Base resume loaded.")

# ===============================================================================================

# ===============================================================================================

# ── Cell 4: Helper Functions ─────────────────────────────────────────────────

def sanitize_filename(s):
    s = re.sub(r'[^\w\s]', '', s).strip()
    return re.sub(r'\s+', '_', s)

def build_filename(title, company=''):
    t = sanitize_filename(title) or 'Resume'
    if company:
        c = sanitize_filename(company)
        return f'{t}_{c}_Kyle_McDermed.pdf'
    return f'{t}_Kyle_McDermed.pdf'

def get_output_path(base_dir, title, company='', history=[]):
    """
    S:\\JobApplications\\Company\\Title_Company_Kyle_McDermed.pdf
    If same title+company already exists in history, appends v2, v3 etc.
    """
    base = Path(base_dir)
    folder = base / sanitize_filename(company) if company else base
    fname_base = build_filename(title, company)  # e.g. Engineer_Citadel_Kyle_McDermed.pdf

    # Count how many times this exact title+company combo exists in history
    key_title   = sanitize_filename(title).lower()
    key_company = sanitize_filename(company).lower() if company else ''
    count = sum(
        1 for h in history
        if sanitize_filename(h.get('title','')).lower() == key_title
        and sanitize_filename(h.get('company','')).lower() == key_company
    )

    if count == 0:
        return folder / fname_base
    else:
        # Prefix with version number: v2_Title_Company_Kyle_McDermed.pdf
        versioned = f'v{count+1}_' + fname_base
        return folder / versioned

def load_history():
    try:
        if HISTORY_FILE.exists():
            return json.loads(HISTORY_FILE.read_text())
    except Exception:
        pass
    return []

def save_history(hist):
    try:
        HISTORY_FILE.write_text(json.dumps(hist, indent=2))
    except Exception as e:
        print(f'Warning: could not save history: {e}')

def find_pdflatex():
    if shutil.which('pdflatex'):
        return shutil.which('pdflatex')
    common = [
        r'C:\Users\kylem\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe',
        r'C:\Program Files\MiKTeX\miktex\bin\x64\pdflatex.exe',
        r'C:\texlive\2024\bin\windows\pdflatex.exe',
    ]
    for p in common:
        if os.path.exists(p):
            return p
    return None

def sanitize_latex(latex):
    # 1. Remove Unicode non-breaking spaces (Claude loves these)
    latex = latex.replace('\xa0', ' ')
    
    # 2. Fix the "4 backslash" bug
    # This ensures that even if Claude sends \\\\, it's reduced to \\
    latex = latex.replace('\\\\\\\\', '\\\\')
    
    # 3. Ensure double backslashes for line breaks don't have spaces between them
    latex = re.sub(r'\\ \+', r'\\\\', latex)
    
    return latex

def compile_latex_to_pdf(latex, out_path, status_cb=print):
    pdflatex = find_pdflatex()
    if not pdflatex:
        raise RuntimeError(
            'pdflatex not found.\n'
            'Install MiKTeX: https://miktex.org/download\n'
            'Then restart Jupyter.'
        )
    status_cb(f'Using: {pdflatex}')
    latex = sanitize_latex(latex)

    with tempfile.TemporaryDirectory() as tmpdir:
        tex_file = Path(tmpdir) / 'resume.tex'
        tex_file.write_text(latex, encoding='utf-8')

        for run in range(2):
            status_cb(f'Pass {run+1}/2 compiling...')
            try:
                result = subprocess.run(
                    [pdflatex, '-interaction=nonstopmode', '-halt-on-error', 'resume.tex'],
                    cwd=tmpdir, capture_output=True, text=True, timeout=120,
                )
            except subprocess.TimeoutExpired:
                raise RuntimeError(
                    'pdflatex timed out (120s).\n'
                    'Run in Command Prompt:\n'
                    '  mpm --install=enumitem\n'
                    '  mpm --install=titlesec\n'
                    '  mpm --install=hyperref\n'
                    'Then restart Jupyter.'
                )

            pdf_exists = (Path(tmpdir) / 'resume.pdf').exists()
            if result.returncode != 0 and not pdf_exists:
                lines = (result.stdout + result.stderr).split('\n')
                errors = [l for l in lines if l.startswith('!') or 'Error' in l]
                summary = '\n'.join(errors[:10]) if errors else (result.stdout + result.stderr)[-1500:]
                raise RuntimeError(f'pdflatex error (pass {run+1}):\n{summary}')
            status_cb(f'Pass {run+1} complete ✅')

        pdf_src = Path(tmpdir) / 'resume.pdf'
        if not pdf_src.exists():
            raise RuntimeError('pdflatex ran but produced no PDF.')
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pdf_src, out_path)
        status_cb(f'Saved → {out_path}')
    return True

# ── Diagnostic ────────────────────────────────────────────────────────────────
history = load_history()
pdflatex_path = find_pdflatex()

print(f'✅ Helper functions ready')
print(f'📋 History entries: {len(history)}')
if pdflatex_path:
    print(f'✅ pdflatex found → {pdflatex_path}')
    try:
        test = subprocess.run([pdflatex_path, '--version'], capture_output=True, text=True, timeout=10)
        print(f'✅ pdflatex version: {test.stdout.split(chr(10))[0]}')
    except Exception as e:
        print(f'⚠️  version check failed: {e}')
else:
    print('⚠️  pdflatex NOT found — install MiKTeX: https://miktex.org/download')


# ===============================================================================================

# ===============================================================================================

# ── Cell 5: Main UI ───────────────────────────────────────────────────────────

STYLE = """
<style>
  .resume-app { font-family: 'DM Mono', 'Courier New', monospace; }
  .app-header { background:#0a0a0f; color:#00ff88; padding:18px 22px;
                border-left:3px solid #00ff88; margin-bottom:16px; }
  .app-header h2 { margin:0; font-size:20px; color:#e8e8f0; }
  .app-header p  { margin:4px 0 0; font-size:11px; color:#555570; }
  .section-lbl { font-size:10px; letter-spacing:.12em; text-transform:uppercase;
                 color:#00ff88; margin:14px 0 5px; }
  .path-bar { background:#16161f; border:1px solid #1e1e2e; padding:9px 14px;
              font-size:11px; color:#00ff88; border-radius:4px; margin:10px 0; }
  .path-bar span { color:#0088ff; }
  .metric-row { display:flex; gap:12px; margin:12px 0; }
  .metric-card { flex:1; background:#111118; border:1px solid #1e1e2e;
                 border-radius:6px; padding:14px; text-align:center; }
  .metric-val  { font-size:26px; font-weight:bold; }
  .metric-lbl  { font-size:9px; color:#555570; text-transform:uppercase;
                 letter-spacing:.1em; margin-top:4px; }
  .history-item { background:#111118; border:1px solid #1e1e2e; border-radius:4px;
                  padding:12px 16px; margin:6px 0; }
  .history-title { color:#e8e8f0; font-weight:bold; font-size:13px; }
  .history-meta  { color:#555570; font-size:10px; margin-top:4px; }
  .ind-badge { display:inline-block; padding:2px 8px; border-radius:3px;
               font-size:9px; font-weight:bold; margin-left:8px; }
  .status-ok  { color:#00ff88; font-size:12px; padding:8px 0; }
  .status-err { color:#ff4466; font-size:12px; padding:8px 0; }
  .status-inf { color:#0088ff; font-size:12px; padding:8px 0; }
</style>
"""

# Color palette cycles through these for any industry string
_IND_PALETTE = [
    ("#00ff88", "rgba(0,255,136,0.15)"),
    ("#0088ff", "rgba(0,136,255,0.15)"),
    ("#ff8800", "rgba(255,136,0,0.15)"),
    ("#b464ff", "rgba(180,100,255,0.15)"),
    ("#ff4466", "rgba(255,68,102,0.15)"),
    ("#00ddff", "rgba(0,221,255,0.15)"),
    ("#ffdd00", "rgba(255,221,0,0.15)"),
    ("#ff6600", "rgba(255,102,0,0.15)"),
    ("#00ffcc", "rgba(0,255,204,0.15)"),
    ("#ff00aa", "rgba(255,0,170,0.15)"),
]
_ind_color_cache = {}

def get_industry_color(industry):
    """Returns (text_color, bg_color) for any industry string, cycling palette."""
    if industry not in _ind_color_cache:
        idx = len(_ind_color_cache) % len(_IND_PALETTE)
        _ind_color_cache[industry] = _IND_PALETTE[idx]
    return _ind_color_cache[industry]

# Keep INDUSTRY_COLORS as a dict for backwards compat but use get_industry_color() going forward
INDUSTRY_COLORS = {}

# ── Widgets ───────────────────────────────────────────────────────────────────
w_style = {'description_width': '110px'}
layout_full  = widgets.Layout(width='100%')
layout_half  = widgets.Layout(width='49%')

w_api = widgets.Password(
    placeholder='sk-ant-...  (your Anthropic API key)',
    description='API Key:',
    layout=layout_full, style=w_style,
    value=os.environ.get('ANTHROPIC_API_KEY', '')
)
w_title = widgets.Text(
    placeholder='e.g. Quantitative Researcher',
    description='Job Title *:',
    layout=layout_half, style=w_style
)
w_company = widgets.Text(
    placeholder='e.g. Citadel Securities',
    description='Company:',
    layout=layout_half, style=w_style
)
w_desc = widgets.Textarea(
    placeholder='Paste the full job description here…',
    description='Job Desc *:',
    layout=widgets.Layout(width='100%', height='180px'),
    style=w_style
)
w_outdir = widgets.Text(
    value=str(OUTPUT_DIR),
    description='Save To:',
    layout=layout_full, style=w_style
)

# Path preview label
w_path_preview = widgets.HTML(value='')

def update_path_preview(change=None):
    title   = w_title.value.strip()
    company = w_company.value.strip()
    folder  = w_outdir.value.strip() or str(OUTPUT_DIR)
    if title:
        full_path = get_output_path(folder, title, company, history)
    else:
        full_path = Path(folder) / 'Job_Company' / 'Job_Title_Company_Kyle_McDermed.pdf'
    rel = str(full_path).replace(folder, '').lstrip('\\').lstrip('/')
    w_path_preview.value = f'<div class="path-bar">📁 {folder}\\<span>{rel}</span></div>'

w_title.observe(update_path_preview, names='value')
w_company.observe(update_path_preview, names='value')
w_outdir.observe(update_path_preview, names='value')
update_path_preview()

# Buttons
btn_generate = widgets.Button(
    description='⚡  Generate & Save PDF',
    button_style='success',
    layout=widgets.Layout(width='240px', height='40px'),
    style={'font_weight': 'bold', 'font_size': '13px'}
)
btn_tex = widgets.Button(
    description='↓  Save .tex backup',
    button_style='info',
    layout=widgets.Layout(width='180px', height='40px'),
    disabled=True
)
btn_metrics = widgets.Button(
    description='📊  Refresh Metrics',
    button_style='warning',
    layout=widgets.Layout(width='180px', height='40px')
)

# Output areas
w_status   = widgets.HTML(value='')
w_progress = widgets.IntProgress(
    value=0, min=0, max=10,
    description='', bar_style='success',
    layout=widgets.Layout(width='100%', visibility='hidden')
)
w_latex_out = widgets.Textarea(
    description='LaTeX:',
    layout=widgets.Layout(width='100%', height='220px'),
    style=w_style, disabled=True
)
w_metrics_out = widgets.Output()
w_history_out = widgets.Output()

current_latex_holder = {'latex': ''}

# ── Generate handler ──────────────────────────────────────────────────────────
def on_generate(b):
    import anthropic

    api_key = w_api.value.strip()
    title   = w_title.value.strip()
    company = w_company.value.strip()
    desc    = w_desc.value.strip()
    out_dir = Path(w_outdir.value.strip() or str(OUTPUT_DIR))

    if not api_key:
        w_status.value = '<p class="status-err">❌ Please enter your Anthropic API key.</p>'
        return
    if not title:
        w_status.value = '<p class="status-err">❌ Please enter a job title.</p>'
        return
    if not desc:
        w_status.value = '<p class="status-err">❌ Please paste the job description.</p>'
        return

    btn_generate.disabled = True
    w_progress.layout.visibility = 'visible'
    w_progress.value = 1

    try:
        # Step 1 — Call Claude
        w_status.value = '<p class="status-inf">🤖 Step 1/3 — Calling Claude AI to tailor resume…</p>'
        w_progress.value = 3

        prompt = f"""You are an expert resume writer and industry classifier. Complete TWO tasks:

TASK 1 — INDUSTRY CLASSIFICATION
Using the job title, company name, and job description, classify this role into the MOST accurate industry from the list below.
Pick the SINGLE best match. "Other" does not exist — you must always find the closest match.

TECHNOLOGY & DIGITAL:
Software as a Service (SaaS), Cybersecurity & Network Security, Cloud Computing (AWS/Azure/GCP),
Artificial Intelligence (LLM Training), Machine Learning Operations (MLOps), Internet of Things (IoT) Development,
Web3 & Blockchain Protocols, Cryptocurrency Exchanges, Decentralized Finance (DeFi), Fintech (Payment Processing),
EdTech (Online Learning Platforms), HealthTech (Electronic Health Records), PropTech (Real Estate Tech),
AdTech (Advertising Systems), Game Development (PC/Console), Mobile App Development,
Augmented Reality (AR) & VR, Digital Forensics, Database Management (SQL/NoSQL), Telecommunications (5G/Fiber),
Semiconductor Design, High-Performance Computing (HPC), Quantum Computing Research,
API Management & Integration, Embedded Systems Engineering

FINANCE, BANKING & INSURANCE:
Investment Banking, Hedge Fund Management, Proprietary Trading (Prop Shops), High-Frequency Trading (HFT),
Quantitative Research, Asset Management, Venture Capital, Private Equity, Retail Banking, Credit Unions,
Mortgage Lending, Life Insurance, Property & Casualty Insurance, Reinsurance, Actuarial Consulting,
Wealth Management, Tax Preparation & Planning, Forensic Accounting, Risk Management (Credit/Market),
Commodities Trading, Foreign Exchange (Forex), Microfinance, Underwriting, Compliance & KYC/AML,
Treasury Management

HEALTHCARE, BIO & LIFE SCIENCES:
Pharmaceuticals, Biotechnology (Genomics), Medical Device Manufacturing, Telemedicine Services,
Bioinformatics, Clinical Research Organizations (CRO), Health Insurance Administration,
Specialized Surgery Centers, Diagnostic Imaging Services, Mental Health / Tele-therapy, Veterinary Medicine,
Home Healthcare Services, Elderly Care & Nursing Homes, Sports Medicine, Nutrition & Dietetics,
Dental Technology & Labs, Orthopedics & Prosthetics, Medical Coding & Billing, Public Health Research,
Laboratory Information Systems

MANUFACTURING & ADVANCED ENGINEERING:
Aerospace & Aviation, Defense & Weapon Systems, Automotive (Electric Vehicles), Autonomous Driving Software,
Industrial Robotics, 3D Printing / Additive Manufacturing, Consumer Electronics, Chemical Manufacturing,
Textile & Apparel Manufacturing, Food & Beverage Processing, Paper & Pulp Production, Steel & Metal Fabrication,
Plastics & Rubber Manufacturing, Optical Instrument Design, Renewable Energy Manufacturing, Ship & Boat Building,
HVAC System Engineering, Toy & Hobby Manufacturing, Precision Instrument Calibration, Industrial Automation Software

MEDIA, ARTS & ENTERTAINMENT:
Streaming Services (Video/Audio), Film Production & Post-Production, Visual Effects (VFX), Music Publishing,
Podcast Production, Digital Marketing Agencies, Search Engine Optimization (SEO), Social Media Management,
Influencer Talent Agencies, News & Journalism, Magazine & Book Publishing, Graphic Design Studios,
UI/UX Design Consulting, Public Relations (PR), Sports Management, E-sports Leagues, Virtual Event Hosting,
Copywriting & Content Strategy, Technical Writing, Photography & Stock Media

ENERGY, NATURAL RESOURCES & ENVIRONMENT:
Solar Power Installation/Tech, Wind Energy Systems, Nuclear Energy Operations, Oil & Gas Exploration,
Petroleum Refining, Natural Gas Distribution, Electrical Power Grid Management, Water Treatment & Management,
Waste Management & Recycling, Environmental Consulting, Carbon Capture Technology, Sustainable Agriculture (AgTech),
Mining (Gold, Lithium, Rare Earths), Forestry & Timber Management, Oceanography & Marine Science,
Meteorology & Weather Data, Geothermal Energy, Wildlife Conservation, Urban Planning & Sustainability, Hydroelectric Power

LOGISTICS, TRAVEL & TRANSPORTATION:
Third-Party Logistics (3PL), Freight Forwarding, E-commerce Fulfillment, Warehousing & Inventory Tech,
Courier & Last-Mile Delivery, Maritime Shipping, Airline Operations, Railroad Transportation,
Public Transit Systems, Fleet Management Software, Hospitality (Hotels & Resorts),
Short-term Rentals (Airbnb Management), Travel Agencies, Car Rental Services, Cruise Line Operations,
Supply Chain Analytics, Cold Chain (Refrigerated) Logistics, Cargo Inspection Services,
Customs Brokerage, Aviation Ground Support

PROFESSIONAL, LEGAL & BUSINESS SERVICES:
Management Consulting, Strategy Consulting, Legal Tech (E-discovery), Corporate Law,
Intellectual Property (Patents), Human Resources (HR) Consulting, Executive Search & Recruiting,
Staffing Agencies, Payroll Services, Market Research, Business Intelligence (BI),
Consumer Behavior Analytics, Translation & Interpretation, Security & Private Investigation,
Facility Management, Grant Writing & Fundraising, Virtual Assistant Agencies,
Customer Success Operations, Outsourced IT Support (MSP), Notary & Document Services

EDUCATION, GOVERNMENT & NON-PROFIT:
Higher Education (Universities), K-12 Online Schooling, Vocational Training,
Corporate Training & Development, Language Learning Apps, Government Contracting (Defense),
Public Policy Think Tanks, Non-Profit Administration, International Development (NGOs),
Museum & Gallery Management, Library & Archival Science, Social Services & Advocacy,
Political Campaign Tech, Urban Development, Disaster Relief Operations,
Scientific Research & Grants, Standardized Testing Services, Academic Publishing,
Student Loan Services, Early Childhood Education

CONSUMER GOODS, RETAIL & E-COMMERCE:
Direct-to-Consumer (DTC) Brands, Fashion & Luxury Goods, Grocery Retail & Delivery,
Furniture & Home Decor, Beauty & Personal Care, Consumer Packaged Goods (CPG),
Sporting Goods, Pet Care & Supplies, Electronics Retail, Jewelry & Watchmaking,
Automotive Parts Retail, Home Improvement (DIY), Subscription Box Services,
Auction Houses, Affiliate Marketing, Dropshipping Operations, Personalized Giftware,
Specialty Food (Vegan/Organic), Baby & Child Products

AGRICULTURE & FOOD PRODUCTION:
Precision Farming (GPS/Drones), Hydroponics & Vertical Farming, Aquaculture (Fish Farming),
Livestock & Dairy Production, Wine Beer & Spirits (Brewing), Cannabis Cultivation/Tech,
Organic Food Certification, Irrigation Systems, Seed Technology (GMO/Hybrid),
Agricultural Machinery Repair, Beekeeping & Honey Production, Poultry Processing,
Commercial Fishing, Horticulture & Landscaping, Soil Science Consulting

REAL ESTATE & CONSTRUCTION:
Commercial Real Estate, Residential Real Estate Sales, Property Management, Real Estate Appraisal,
Architecture & Building Design, Civil Engineering (Bridges/Roads), Smart Home Integration,
Interior Design, Construction Management, Heavy Equipment Rental, Land Surveying,
Real Estate Investment Trusts (REITs), Home Inspection, Sustainable Building Materials, Urban Redevelopment

SPECIALIZED & NICHE:
Transcription Services, Content Moderation, Search Engine Evaluation, Data Labeling for AI,
Online Tutoring (Math/CS), Resume Writing Services, Patent Research, Mystery Shopping (Digital),
User Testing (Apps/Websites), Voiceover Artistry, Virtual Bookkeeping, Remote Proctoring,
Lead Generation, Appointment Setting, Ghostwriting, Cryogenics, Nanotechnology,
Industrial Diamond Production, Fragrance & Flavor Science, Geophysics, Ballistics Testing,
Non-Destructive Testing (NDT), Ocean Mining, Space Tourism Support, Satellite Communications,
High-Security Shredding, Laboratory Equipment Repair, Industrial Dye & Pigment,
Carbon Fiber Manufacturing, Composite Materials Research

"Other" does not exist in this list — always pick the closest real match.
RESPOND with ONLY the exact industry name from the list above. No explanation, no punctuation.

TASK 2 — RESUME TAILORING
Tailor Kyle McDermed's LaTeX resume to precisely match this job.

JOB TITLE: {title}
{f'COMPANY: {company}' if company else ''}

JOB DESCRIPTION:
{desc}

BASE RESUME (LaTeX):
{BASE_RESUME}

TAILORING RULES:

STEP 0 — MATCH SCORING (do this first, silently):
- Kyle's core skills: C++, Python, software engineering, algorithmic trading, quantitative finance, market data, futures trading.
- Score how closely the job description matches Kyle's skillset as a percentage (0-100%).

STEP 1 — PROFESSIONAL SUMMARY:
- If match score >= 60%: Rewrite the summary to mirror the job's language and priorities directly.
- If match score < 60%: Begin the summary with "Looking to transition into [industry/field name] — " then briefly describe Kyle's transferable background. Make it honest and aspirational, not misleading.
- If match score = 0% (completely unrelated field): Begin with "Eager to break into [field] as a junior candidate — bringing strong analytical and technical foundations from software engineering and trading systems."

STEP 2 — PROFESSIONAL EXPERIENCE:
- Rewrite every bullet point using keywords and phrasing from the job description.
- Never fabricate specific technologies or credentials Kyle does not have.
- Emphasize transferable skills where direct experience doesn't exist.
- If software-focused → emphasize Entain role first. If trading/quant-focused → emphasize ARB Trading first.

STEP 3 — CAREER SABBATICAL BULLETS (always exactly 3 bullets, tailored to THIS job):
- Bullet 1: "Conducted dedicated research into [job industry/field name] and its core systems and workflows"
- Bullet 2: "Developed a foundation in [the 2-3 highest-correlated skills the job asks for] through independent study and project work"
- Bullet 3: "Actively networked with professionals in [industry name] as a deliberate step toward breaking into the field"

SKILLS SECTION RULES — follow these exactly:
4. The \textbf{{Languages:}} bullet point must NEVER be changed. Keep it exactly as-is.
5. For every other skill bullet point (non-Languages), do the following:
   a. Score each existing bullet by how closely it correlates to what THIS specific job is asking for.
   b. KEEP bullets that closely align with the job requirements.
   c. DROP bullets that have weak or no correlation to this specific job.
   d. For each dropped bullet, replace it with a NEW bullet covering the most important missing skills, tools, technologies, or protocols the job asks for that are not already covered elsewhere.
   e. Name each new bullet with an accurate all-encompassing label (e.g. \textbf{{Exchange Protocols:}}, \textbf{{Market Data Systems:}}, \textbf{{Infrastructure and DevOps:}}, \textbf{{Messaging Frameworks:}}, etc.)
   f. List the specific technologies/skills from the job description under the new bullet.
6. The goal: every skill bullet except Languages should directly mirror what this job asks for. A recruiter scanning Skills should see their own requirements reflected back.

FORMATTING RULES:
7. Keep all LaTeX macros and document structure exactly the same — only change text content.
8. Use only \\ (two backslashes) for line breaks — never \\\\ (four backslashes).

RESPOND IN THIS EXACT FORMAT — nothing else before or after:
INDUSTRY: [category]
LATEX:
[full LaTeX document]"""

        client = anthropic.Anthropic(api_key=api_key)
        msg    = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}],
        )

        raw         = msg.content[0].text.strip()
        ind_match   = re.search(r"^INDUSTRY:\s*(.+)", raw, re.MULTILINE)
        latex_match = re.search(r"LATEX:\s*\n([\s\S]+)", raw)
        industry    = ind_match.group(1).strip() if ind_match else "Other"
        latex       = latex_match.group(1).strip() if latex_match else raw
        latex       = re.sub(r"^```[a-z]*\n?", "", latex, flags=re.IGNORECASE)
        latex       = re.sub(r"\n?```$", "", latex).strip()

        current_latex_holder['latex'] = latex
        w_latex_out.value    = latex
        w_latex_out.disabled = False
        btn_tex.disabled     = False
        w_progress.value     = 6

        # Step 2 — Compile PDF
        w_status.value = '<p class="status-inf">📄 Step 2/3 — Compiling LaTeX → PDF…</p>'
        pdf_path = get_output_path(out_dir, title, company, history)

        def status_cb(s):
            w_status.value = f'<p class="status-inf">📄 {s}</p>'

        compile_latex_to_pdf(latex, pdf_path, status_cb)
        w_progress.value = 9

        # Step 3 — Save history
        w_status.value = '<p class="status-inf">💾 Step 3/3 — Saving to history…</p>'
        entry = {
            "id":       int(datetime.now().timestamp() * 1000),
            "title":    title,
            "company":  company,
            "desc":     desc,
            "industry": industry,
            "latex":    latex,
            "pdf_path": str(pdf_path),
            "date":     datetime.now().strftime("%Y-%m-%d  %H:%M"),
        }
        history.insert(0, entry)
        save_history(history)
        w_progress.value = 10

        col, bg = get_industry_color(industry)
        w_status.value = f"""
            <p class="status-ok">✅ Done! PDF saved to: <strong>{pdf_path}</strong></p>
            <p style="font-size:11px;color:#555570;">Industry detected: 
              <span style="color:{col};background:{bg};padding:2px 8px;border-radius:3px;">{industry}</span>
            </p>"""

        refresh_metrics()
        refresh_history()

    except Exception as e:
        w_status.value = f'<p class="status-err">❌ Error: {str(e)[:300]}</p>'
    finally:
        btn_generate.disabled = False
        w_progress.layout.visibility = 'hidden'

def on_save_tex(b):
    latex = current_latex_holder.get('latex', '')
    if not latex:
        return
    title   = w_title.value.strip()
    fname   = build_filename(title, w_company.value.strip()).replace('.pdf', '.tex')
    out_dir = Path(w_outdir.value.strip() or str(OUTPUT_DIR))
    out_dir.mkdir(parents=True, exist_ok=True)
    tex_path = out_dir / fname
    tex_path.write_text(latex, encoding='utf-8')
    w_status.value = f'<p class="status-ok">✅ .tex backup saved to: {tex_path}</p>'

# ── Metrics ───────────────────────────────────────────────────────────────────
def refresh_metrics(b=None):
    with w_metrics_out:
        clear_output(wait=True)
        h = history
        total = len(h)

        ind_counts   = {}
        title_counts = {}
        for item in h:
            ind = item.get('industry', 'Other')
            ind_counts[ind]       = ind_counts.get(ind, 0) + 1
            title_counts[item['title']] = title_counts.get(item['title'], 0) + 1

        top_ind   = max(ind_counts, key=ind_counts.get) if ind_counts else '—'
        top_count = ind_counts.get(top_ind, 0)
        top_col   = get_industry_color(top_ind)[0]

        cards_html = f"""
        <div class="metric-row">
          <div class="metric-card">
            <div style="height:2px;background:#00ff88;margin-bottom:10px"></div>
            <div class="metric-val" style="color:#00ff88">{total}</div>
            <div class="metric-lbl">Total Resumes</div>
          </div>
          <div class="metric-card">
            <div style="height:2px;background:#0088ff;margin-bottom:10px"></div>
            <div class="metric-val" style="color:#0088ff">{len(ind_counts)}</div>
            <div class="metric-lbl">Industries</div>
          </div>
          <div class="metric-card">
            <div style="height:2px;background:#ff8800;margin-bottom:10px"></div>
            <div class="metric-val" style="color:#ff8800">{len(title_counts)}</div>
            <div class="metric-lbl">Unique Titles</div>
          </div>
          <div class="metric-card">
            <div style="height:2px;background:#ff4466;margin-bottom:10px"></div>
            <div class="metric-val" style="color:{top_col};font-size:14px;padding-top:6px">{top_ind}</div>
            <div class="metric-lbl">Top Industry — {top_count} resume{'s' if top_count!=1 else ''}</div>
          </div>
        </div>"""

        # Industry bars
        bars_html = '<p style="font-size:9px;letter-spacing:.12em;text-transform:uppercase;color:#555570;margin:14px 0 8px">INDUSTRY BREAKDOWN</p>'
        if ind_counts:
            max_v = max(ind_counts.values())
            for ind, cnt in sorted(ind_counts.items(), key=lambda x: -x[1]):
                col, bg = get_industry_color(ind)
                pct = int(cnt / max_v * 100)
                bars_html += f"""
                <div style="display:flex;align-items:center;gap:10px;margin:6px 0">
                  <div style="width:180px;font-size:11px;color:#e8e8f0">{ind}</div>
                  <div style="flex:1;background:#1e1e2e;height:5px;border-radius:3px">
                    <div style="width:{pct}%;background:{col};height:5px;border-radius:3px"></div>
                  </div>
                  <div style="font-size:10px;color:#555570;width:60px">{cnt} resume{'s' if cnt!=1 else ''}</div>
                </div>"""

        # Title chips
        chips_html = '<p style="font-size:9px;letter-spacing:.12em;text-transform:uppercase;color:#555570;margin:14px 0 8px">RESUME COUNT BY JOB TITLE</p><div style="display:flex;flex-wrap:wrap;gap:6px">'
        for t, c in sorted(title_counts.items(), key=lambda x: -x[1]):
            badge = f'<span style="background:#00ff88;color:#000;font-weight:bold;padding:1px 5px;border-radius:2px;font-size:9px;margin-left:5px">{c}</span>' if c > 1 else ''
            chips_html += f'<span style="background:#16161f;border:1px solid #1e1e2e;padding:4px 10px;border-radius:3px;font-size:10px;color:#e8e8f0">{t}{badge}</span>'
        chips_html += '</div>'

        display(HTML(STYLE + '<div class="resume-app">' + cards_html + bars_html + (chips_html if total else '') + '</div>'))

# ── History ───────────────────────────────────────────────────────────────────
def refresh_history(b=None):
    with w_history_out:
        clear_output(wait=True)
        if not history:
            display(HTML('<p style="color:#555570;font-family:monospace;padding:12px">No resumes generated yet.</p>'))
            return

        for idx, item in enumerate(history):
            col, bg = get_industry_color(item.get('industry','Unknown'))
            fname = build_filename(item['title'], item.get('company',''))

            # Buttons
            btn_load = widgets.Button(
                description='↩ Load & Edit',
                button_style='info',
                layout=widgets.Layout(width='120px', height='28px'),
                style={'font_size': '10px'}
            )
            btn_view_desc = widgets.Button(
                description='📋 Description',
                button_style='',
                layout=widgets.Layout(width='120px', height='28px'),
                style={'font_size': '10px'}
            )
            btn_delete = widgets.Button(
                description='🗑 Delete',
                button_style='danger',
                layout=widgets.Layout(width='80px', height='28px'),
                style={'font_size': '10px'}
            )

            btn_row = widgets.HBox(
                [btn_load, btn_view_desc, btn_delete],
                layout=widgets.Layout(gap='4px', justify_content='flex-end', align_items='center')
            )

            # Info HTML (left side)
            info_html = widgets.HTML(value=f'''
                <div style="font-family:'Courier New',monospace">
                  <div style="color:#e8e8f0;font-weight:bold;font-size:12px">
                    {item["title"]}{(" · " + item["company"]) if item.get("company") else ""}
                  </div>
                  <div style="color:#555570;font-size:10px;margin-top:4px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                    <span>{item.get("date","")}</span>
                    <span style="color:{col};background:{bg};padding:2px 7px;border-radius:3px;font-weight:bold">{item.get("industry","Other")}</span>
                    <span style="color:#333">{fname}</span>
                  </div>
                </div>
            ''')

            # Card = info left + buttons right
            card = widgets.HBox(
                [info_html, btn_row],
                layout=widgets.Layout(
                    width='100%',
                    justify_content='space-between',
                    align_items='center',
                    padding='10px 14px',
                    margin='0 0 2px 0',
                    border='1px solid #1e1e2e',
                )
            )
            card.add_class('history-item')

            # Description area (hidden by default)
            desc_out = widgets.Output(
                layout=widgets.Layout(
                    width='100%',
                    margin='0 0 10px 0'
                )
            )
            showing = [False]

            def make_loader(it):
                def load(b):
                    w_title.value        = it.get('title', '')
                    w_company.value      = it.get('company', '')
                    w_desc.value         = it.get('desc', '')
                    w_latex_out.value    = it.get('latex', '')
                    w_latex_out.disabled = False
                    btn_tex.disabled     = False
                    update_path_preview()
                    w_status.value = f'<p class="status-ok">↩ Loaded <strong>{it["title"]}</strong> — edit fields and click Generate for a new version.</p>'
                return load

            def make_desc_toggler(it, out, state, btn):
                def toggle(b):
                    if not state[0]:
                        state[0] = True
                        btn.description = '▲ Hide'
                        with out:
                            clear_output(wait=True)
                            display(HTML(f'''
                            <div style="background:#16161f;border:1px solid #1e1e2e;border-top:none;
                                        padding:14px 16px;font-size:11px;color:#c8c8d8;
                                        white-space:pre-wrap;max-height:220px;overflow-y:auto;
                                        font-family:'Courier New',monospace;line-height:1.6">
                            {it.get("desc","No description saved.")}
                            </div>
                            '''))
                    else:
                        state[0] = False
                        btn.description = '📋 Description'
                        with out:
                            clear_output(wait=True)
                return toggle

            def make_deleter(it):
                def delete(b):
                    history[:] = [h for h in history if h['id'] != it['id']]
                    save_history(history)
                    refresh_history()
                    refresh_metrics()
                return delete

            btn_load.on_click(make_loader(item))
            btn_view_desc.on_click(make_desc_toggler(item, desc_out, showing, btn_view_desc))
            btn_delete.on_click(make_deleter(item))

            display(card)
            display(desc_out)


btn_generate.on_click(on_generate)
btn_tex.on_click(on_save_tex)
btn_metrics.on_click(refresh_metrics)

print("✅ UI widgets ready. Run Cell 6 to display the app.")

# ===============================================================================================

# ===============================================================================================

# ── Cell 6: Display the App ───────────────────────────────────────────────────
display(HTML(STYLE + """
<div class="resume-app">
  <div class="app-header">
    <h2>⚡ Kyle's Resume Tailor</h2>
    <p>Generate · Compile LaTeX · Save PDF → S:\\JobApplications</p>
  </div>
</div>
"""))

display(HTML('<p class="section-lbl" style="font-family:monospace">🔑 API KEY</p>'))
display(w_api)

display(HTML('<p class="section-lbl" style="font-family:monospace">📝 JOB DETAILS</p>'))
display(widgets.HBox([w_title, w_company]))
display(w_desc)

display(HTML('<p class="section-lbl" style="font-family:monospace">📁 OUTPUT FOLDER</p>'))
display(w_outdir)
display(w_path_preview)

display(widgets.HBox([btn_generate, btn_tex, btn_metrics]))
display(w_status)
display(w_progress)

display(HTML('<p class="section-lbl" style="font-family:monospace">📄 TAILORED LaTeX OUTPUT</p>'))
display(w_latex_out)

display(HTML('<hr style="border-color:#1e1e2e;margin:20px 0">'))
display(HTML('<p class="section-lbl" style="font-family:monospace">📊 METRICS</p>'))
display(w_metrics_out)
refresh_metrics()

display(HTML('<p class="section-lbl" style="font-family:monospace">📋 APPLICATION HISTORY</p>'))
display(w_history_out)
refresh_history()






