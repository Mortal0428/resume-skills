#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Resume Optimizer v2.0 - Theme Switcher + Inline Edit + Photo"""
import json, os, sys, base64, html as html_mod, datetime

def _enc():
    for s in (sys.stdout, sys.stderr):
        r = getattr(s, "reconfigure", None)
        if callable(r):
            try: r(encoding="utf-8", errors="replace")
            except: pass
_enc()

def read_pdf(fp):
    try:
        import fitz
        doc = fitz.open(fp)
        txt = "\n".join(p.get_text() for p in doc)
        doc.close()
        return txt.strip()
    except: return ""

def read_docx(fp):
    try:
        from docx import Document
        doc = Document(fp)
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for tb in doc.tables:
            for row in tb.rows:
                for cell in row.cells:
                    if cell.text.strip(): parts.append(cell.text.strip())
        text = "\n".join(parts).strip()
        # XML fallback: if python-docx reads nothing (text boxes), try zipfile
        if len(text) < 50:
            try:
                import zipfile, re
                with zipfile.ZipFile(fp) as z:
                    xml = z.read("word/document.xml").decode("utf-8")
                fb = "".join(re.findall(r'<w:t[^>]*>([^<]+)</w:t>', xml))
                if len(fb) > len(text):
                    text = fb.strip()
            except: pass
        return text
    except: return ""

def read_txt(fp):
    for enc in ("utf-8","gbk","gb2312","latin-1"):
        try:
            with open(fp,"r",encoding=enc) as f: return f.read().strip()
        except: continue
    return ""

def extract_docx_photo(fp):
    try:
        from docx import Document
        doc = Document(fp)
        for rel in doc.part.rels.values():
            if "image" in rel.reltype:
                img = rel.target_part.blob
                ct = rel.target_part.content_type
                ext = ct.split("/")[-1]
                mime = "image/jpeg" if ext in ("jpeg","jpg") else "image/" + ext
                b64 = base64.b64encode(img).decode("ascii")
                return "data:" + mime + ";base64," + b64
    except: pass
    # XML fallback: extract from word/media/ directory
    try:
        import zipfile
        with zipfile.ZipFile(fp) as z:
            images = [n for n in z.namelist() if n.startswith("word/media/") and any(n.lower().endswith(e) for e in (".jpg",".jpeg",".png"))]
            if images:
                img_data = z.read(images[0])
                if images[0].lower().endswith((".jpg",".jpeg")):
                    mime = "image/jpeg"
                else:
                    mime = "image/png"
                b64 = base64.b64encode(img_data).decode("ascii")
                return "data:" + mime + ";base64," + b64
    except: pass
    return ""


def read_image(fp):
    """OCR image files using rapidocr-onnxruntime"""
    try:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()
        result, _ = ocr(fp)
        if result:
            result.sort(key=lambda x: (x[0][0][1], x[0][0][0]))
            lines = [item[1] for item in result]
            return "\n".join(lines)
    except Exception:
        pass
    return ""

def extract_image_photo(fp):
    """Extract headshot from image using face detection"""
    try:
        import cv2
        import base64 as _b64
        img = cv2.imread(fp)
        if img is None:
            return ""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        if len(faces) > 0:
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
            pad = int(max(w, h) * 0.1)
            x1 = max(0, x - pad)
            y1 = max(0, y - pad)
            x2 = min(img.shape[1], x + w + pad)
            y2 = min(img.shape[0], y + h + pad)
            face_img = img[y1:y2, x1:x2]
            _, buffer = cv2.imencode(".jpg", face_img)
            b64 = _b64.b64encode(buffer).decode("ascii")
            return "data:image/jpeg;base64," + b64
    except Exception:
        pass
    return ""

def read_resume(fp):
    if not os.path.isfile(fp): return {"error": "File not found: " + fp}
    ext = os.path.splitext(fp)[1].lower()
    image_exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff", ".tif"}
    readers = {".pdf": read_pdf, ".docx": read_docx, ".txt": read_txt, ".text": read_txt, ".md": read_txt}

    if ext in image_exts:
        text = read_image(fp)
        if not text: return {"error": "OCR failed or empty image"}
        result = {"status":"success","file_path":fp,"file_type":ext,"text":text,"char_count":len(text)}
        photo = extract_image_photo(fp)
        if photo: result["photo_b64"] = photo
        return result

    if ext not in readers: return {"error": "Unsupported: " + ext}
    text = readers[ext](fp)
    if not text: return {"error": "Empty or unreadable"}
    result = {"status":"success","file_path":fp,"file_type":ext,"text":text,"char_count":len(text)}
    if ext == ".docx":
        photo = extract_docx_photo(fp)
        if photo: result["photo_b64"] = photo
    return result

def _timestamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M")

# --- HTML Builder ---
def _esc(t): return html_mod.escape(str(t)) if t else ""

def _build_header(d):
    name = _esc(d.get("name",""))
    phone = _esc(d.get("phone",""))
    email = _esc(d.get("email",""))
    birth = _esc(d.get("birth_date","") or d.get("birthday",""))
    birthplace = _esc(d.get("birthplace","") or d.get("address",""))
    photo = d.get("photo_b64","") or d.get("photo","") or d.get("photo_path","") or d.get("avatar","") or d.get("headshot","")
    line1 = []
    line2 = []
    if birth: line1.append('<span class="c-label">出生年月：</span>' + birth)
    if phone: line1.append('<span class="c-label">联系电话：</span>' + phone)
    if birthplace: line2.append('<span class="c-label">籍贯：</span>' + birthplace)
    if email: line2.append('<span class="c-label">邮箱：</span>' + email)
    rows = []
    if line1: rows.append('<div>' + '<span class="c-sep">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</span>'.join(line1) + '</div>')
    if line2: rows.append('<div>' + '<span class="c-sep">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</span>'.join(line2) + '</div>')
    ph = ""
    if photo: ph = '<img class="resume-photo" src="' + html_mod.escape(str(photo), quote=True) + '" alt="证件照">'
    return '<div class="header"><div class="header-left"><h1 class="editable" contenteditable="true">' + name + '</h1><div class="header-contact">' + "".join(rows) + '</div></div>' + ph + '</div>'

def _build_edu(edu):
    if not edu: return ""
    items = edu if isinstance(edu, list) else [edu]
    rows = []
    for e in items:
        school = _esc(e.get("school",""))
        major = _esc(e.get("major",""))
        degree = _esc(e.get("degree",""))
        period = _esc(e.get("period",""))
        courses = e.get("courses",[])
        honors = e.get("honors","")
        detail = " | ".join(p for p in [major, degree] if p)
        ch = ""
        if courses:
            ch = '<div class="edu-courses">\u2022 主修课程：' + _esc("、".join(courses)) + '</div>'
        hh = ""
        if honors:
            hh = '<div class="edu-courses">\u2022 奖项荣誉：' + _esc(honors) + '</div>'
        rows.append('<div class="edu-row"><div class="edu-left"><span class="edu-school editable" contenteditable="true">' + school + '</span><span class="edu-detail editable" contenteditable="true">' + detail + '</span></div><span class="edu-date editable" contenteditable="true">' + period + '</span></div>' + ch + hh)
    return '<div class="section"><h2 class="section-title">教育背景</h2>' + "".join(rows) + '</div>'

def _build_exp(exps):
    if not exps: return ""
    sections = {}
    for item in exps:
        sec = item.get("section","经历")
        sections.setdefault(sec,[]).append(item)
    parts = []
    section_order = ["工作经历", "实习经历", "项目经历", "校园经历", "经历"]
    ordered_keys = [k for k in section_order if k in sections]
    remaining_keys = [k for k in sections if k not in section_order]
    for sec_name in ordered_keys + remaining_keys:
        items = sections[sec_name]
        rows = []
        for it in items:
            company = _esc(it.get("company",""))
            role = _esc(it.get("role","") or it.get("title",""))
            period = _esc(it.get("period",""))
            narrative = it.get("narrative")
            if narrative and isinstance(narrative, dict):
                bl = ""
                intro = narrative.get("intro","")
                if intro:
                    bl += '<li><strong class="editable" contenteditable="true">项目简介：</strong><span class="editable" contenteditable="true">' + _esc(intro) + '</span></li>'
                process = narrative.get("process",[])
                if process:
                    bl += '<li><strong class="editable" contenteditable="true">项目过程：</strong></li>'
                    for idx, step in enumerate(process):
                        step_name = _esc(step.get("step",""))
                        step_desc = _esc(step.get("desc",""))
                        symbol = chr(0x2460 + idx) if idx < 10 else str(idx+1)
                        step_text = (step_name + '：' + step_desc) if step_name and step_desc else (step_name or step_desc)
                        bl += '<li style="padding-left:16px"><strong class="editable" contenteditable="true">' + symbol + '步骤：</strong><span class="editable" contenteditable="true">' + step_text + '</span></li>'
                result = narrative.get("result","")
                if result:
                    bl += '<li><strong class="editable" contenteditable="true">项目成果：</strong><span class="editable" contenteditable="true">' + _esc(result) + '</span></li>'
            else:
                bullets = it.get("bullets",[])
                if not bullets:
                    for k,lb in [("situation","背景"),("task","职责"),("action","行动"),("result","成果")]:
                        v = it.get(k,"")
                        if v: bullets.append({"label":lb,"text":v})
                bl = ""
                for b in bullets:
                    lb = _esc(b.get("label",""))
                    bt = _esc(b.get("text",""))
                    if lb and bt:
                        bl += '<li><strong class="editable" contenteditable="true">' + lb + '\uff1a</strong><span class="editable" contenteditable="true">' + bt + '</span></li>'
                    elif bt:
                        bl += '<li><span class="editable" contenteditable="true">' + bt + '</span></li>'
            rows.append('<div class="exp-block"><div class="exp-header"><span class="exp-company editable" contenteditable="true">' + company + '</span><span class="exp-role editable" contenteditable="true">' + role + '</span><span class="exp-date editable" contenteditable="true">' + period + '</span></div><ul class="bullet-list">' + bl + '</ul></div>')
        parts.append('<div class="section"><h2 class="section-title">' + _esc(sec_name) + '</h2>' + "".join(rows) + '</div>')
    return "".join(parts)
def _build_skills(skills):
    if not skills: return ""
    rows = []
    for s in skills:
        lb = _esc(s.get("label","") if isinstance(s, dict) else "")
        tx = _esc(s.get("text","") if isinstance(s, dict) else s)
        if lb and tx:
            rows.append('<div class="skill-item"><strong class="editable" contenteditable="true">' + lb + '\uff1a</strong><span class="editable" contenteditable="true">' + tx + '</span></div>')
        elif tx:
            rows.append('<div class="skill-item"><span class="editable" contenteditable="true">• ' + tx + '</span></div>')
    return '<div class="section"><h2 class="section-title">技能特长</h2>' + "".join(rows) + '</div>'

def _build_self_eval(value):
    if not value: return ""
    if isinstance(value, list):
        rows = []
        for item in value:
            if isinstance(item, dict):
                lb = _esc(item.get("label",""))
                tx = _esc(item.get("text",""))
                rows.append('<div class="skill-item"><strong class="editable" contenteditable="true">' + lb + '\uff1a</strong><span class="editable" contenteditable="true">' + tx + '</span></div>')
            else:
                rows.append('<div class="skill-item editable" contenteditable="true">• ' + _esc(item) + '</div>')
        return '<div class="section"><h2 class="section-title">自我评价</h2>' + "".join(rows) + '</div>'
    return '<div class="section"><h2 class="section-title">自我评价</h2><p class="self-eval editable" contenteditable="true">' + _esc(value) + '</p></div>'

# --- Theme CSS ---
SIMPLE_CSS = "body{background:#f0f0f0}.resume{background:#fff;max-width:210mm;margin:20px auto;padding:18mm 20mm 14mm;box-shadow:0 1px 6px rgba(0,0,0,.08)}.header{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:10px;border-bottom:2px solid #2c3e50;margin-bottom:14px}.header h1{font-size:22px;font-weight:700;color:#1a1a1a;letter-spacing:1px;margin-bottom:4px}.header-contact{font-size:12px;color:#555;line-height:1.8}.c-label{color:#888;margin-right:4px}.section-title{font-size:14px;font-weight:700;color:#2c3e50;border-bottom:1px solid #ddd;padding-bottom:3px;margin:14px 0 8px}.edu-row{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:2px;font-size:13px}.edu-left{display:flex;align-items:baseline;gap:6px}.edu-school{font-weight:700}.edu-detail{color:#555}.edu-date{color:#888;font-size:12px;white-space:nowrap}.edu-courses{font-size:12px;color:#666;margin:2px 0 6px;line-height:1.6}.exp-header{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px}.exp-company{font-weight:700;font-size:13px}.exp-role{color:#555;font-size:13px;margin-left:8px}.exp-date{color:#888;font-size:12px;white-space:nowrap}.bullet-list{margin:0;padding-left:14px}.bullet-list li{font-size:12.5px;line-height:1.6;color:#444;margin-bottom:2px}.skill-item{font-size:12.5px;line-height:1.6;color:#444;margin-bottom:2px;padding-left:14px}.self-eval{font-size:12.5px;line-height:1.6;color:#444}.resume-photo{width:108px;height:144px;object-fit:cover;border-radius:4px;border:1px solid #ddd;flex-shrink:0}"

BUSINESS_CSS = "body{background:#f5f5f0}.resume{background:#fff;max-width:210mm;margin:20px auto;padding:16mm 18mm 12mm;box-shadow:0 1px 6px rgba(0,0,0,.08);font-size:12px}.header{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:8px;border-bottom:2.5px solid #1a3a5c;margin-bottom:10px}.header h1{font-size:20px;font-weight:700;color:#1a3a5c;letter-spacing:.5px;margin-bottom:3px}.header-contact{font-size:11.5px;color:#555;line-height:1.7}.c-label{color:#1a3a5c;font-weight:600;margin-right:3px}.section-title{font-size:13px;font-weight:700;color:#1a3a5c;border-bottom:1.5px solid #1a3a5c;padding-bottom:2px;margin:10px 0 6px;letter-spacing:.5px}.edu-row{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:1px;font-size:12px}.edu-left{display:flex;align-items:baseline;gap:5px}.edu-school{font-weight:700;color:#1a3a5c}.edu-detail{color:#444}.edu-date{color:#666;font-size:11px;white-space:nowrap}.edu-courses{font-size:11px;color:#666;margin:1px 0 4px;line-height:1.5}.exp-header{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:3px}.exp-company{font-weight:700;font-size:12px;color:#1a3a5c}.exp-role{color:#555;font-size:12px;margin-left:6px}.exp-date{color:#666;font-size:11px;white-space:nowrap}.bullet-list{margin:0;padding-left:12px}.bullet-list li{font-size:11.5px;line-height:1.55;color:#333;margin-bottom:1px}.skill-item{font-size:11.5px;line-height:1.55;color:#333;margin-bottom:1px;padding-left:12px}.self-eval{font-size:11.5px;line-height:1.55;color:#333}.resume-photo{width:100px;height:133px;object-fit:cover;border-radius:2px;border:1px solid #ccc;flex-shrink:0}"

TECH_CSS = "body{background:#eef2f7}.resume{background:#fff;max-width:210mm;margin:20px auto;padding:18mm 20mm 14mm;box-shadow:0 2px 12px rgba(0,0,0,.06)}.header{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:10px;border-bottom:2px solid #3b82f6;margin-bottom:14px}.header h1{font-size:22px;font-weight:700;color:#1e293b;letter-spacing:.5px;margin-bottom:4px}.header-contact{font-size:12px;color:#64748b;line-height:1.8}.c-label{color:#3b82f6;font-weight:600;margin-right:4px}.section-title{font-size:14px;font-weight:700;color:#3b82f6;border-bottom:2px solid #e2e8f0;padding-bottom:4px;margin:14px 0 8px}.edu-row{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:2px;font-size:13px}.edu-left{display:flex;align-items:baseline;gap:6px}.edu-school{font-weight:700;color:#1e293b}.edu-detail{color:#475569}.edu-date{color:#94a3b8;font-size:12px;white-space:nowrap}.edu-courses{font-size:12px;color:#64748b;margin:2px 0 6px;line-height:1.6}.exp-header{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px}.exp-company{font-weight:700;font-size:13px;color:#1e293b}.exp-role{color:#3b82f6;font-size:13px;margin-left:8px}.exp-date{color:#94a3b8;font-size:12px;white-space:nowrap}.bullet-list{margin:0;padding-left:14px}.bullet-list li{font-size:12.5px;line-height:1.6;color:#334155;margin-bottom:2px}.bullet-list li strong{color:#3b82f6}.skill-item{font-size:12.5px;line-height:1.6;color:#334155;margin-bottom:2px;padding-left:14px}.skill-item strong{color:#3b82f6}.self-eval{font-size:12.5px;line-height:1.6;color:#334155}.resume-photo{width:108px;height:144px;object-fit:cover;border-radius:6px;border:2px solid #3b82f6;flex-shrink:0}"


ELEGANT_CSS = "body{background:#f7f3f8}.resume{background:#fff;max-width:210mm;margin:20px auto;padding:18mm 20mm 14mm;box-shadow:0 8px 28px rgba(108,79,120,.12)}.header{display:flex;justify-content:space-between;align-items:flex-start;padding-bottom:10px;border-bottom:2px solid #9b6aa6;margin-bottom:14px}.header h1{font-size:22px;font-weight:700;color:#3f2a45;letter-spacing:.5px;margin-bottom:4px}.header-contact{font-size:12px;color:#6b5a70;line-height:1.8}.c-label{color:#9b6aa6;font-weight:600;margin-right:4px}.c-sep{display:inline-block;width:28px}.section-title{font-size:14px;font-weight:700;color:#8a4f98;border-bottom:1px solid #eadfec;padding-bottom:4px;margin:14px 0 8px}.edu-row{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:2px;font-size:13px}.edu-left{display:flex;align-items:baseline;gap:6px}.edu-school{font-weight:700;color:#3f2a45}.edu-detail{color:#6b5a70}.edu-date{color:#9a879e;font-size:12px;white-space:nowrap}.edu-courses{font-size:12px;color:#6b5a70;margin:2px 0 6px;line-height:1.6}.exp-header{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:4px}.exp-company{font-weight:700;font-size:13px;color:#3f2a45}.exp-role{color:#8a4f98;font-size:13px;margin-left:8px}.exp-date{color:#9a879e;font-size:12px;white-space:nowrap}.bullet-list{margin:0;padding-left:14px}.bullet-list li{font-size:12.5px;line-height:1.6;color:#4d4350;margin-bottom:2px}.bullet-list li strong{color:#6f3f7b}.skill-item{font-size:12.5px;line-height:1.6;color:#4d4350;margin-bottom:2px;padding-left:14px}.skill-item strong{color:#6f3f7b}.self-eval{font-size:12.5px;line-height:1.6;color:#4d4350}.resume-photo{width:108px;height:144px;object-fit:cover;border-radius:6px;border:1px solid #d7bfdc;flex-shrink:0}"
THEME_MAP = {"simple": SIMPLE_CSS, "business": BUSINESS_CSS, "tech": TECH_CSS, "elegant": ELEGANT_CSS}

# --- HTML Template (built with .replace() to avoid .format() / CSS brace conflicts) ---

HTML_HEAD = (
    '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">'
    '<meta name="viewport" content="width=device-width,initial-scale=1.0">'
    '<title>{name} - Resume</title>'
    '<style>*{margin:0;padding:0;box-sizing:border-box}'
    'body{font-family:"PingFang SC","Microsoft YaHei","Source Han Sans SC",sans-serif;color:#333;line-height:1.55;font-size:13px}'
    '.editable:hover{outline:1px dashed rgba(59,130,246,.4);outline-offset:2px;cursor:text}'
    '.editable:focus{outline:2px solid #3b82f6;outline-offset:2px;background:rgba(59,130,246,.03)}'
    '.toolbar{position:fixed;top:0;left:0;right:0;z-index:1000;background:#1e293b;padding:8px 20px;display:flex;align-items:center;gap:10px;box-shadow:0 2px 8px rgba(0,0,0,.2)}'
    '.toolbar .brand{color:#fff;font-weight:700;font-size:14px;margin-right:12px}'
    '.toolbar button{background:#334155;color:#e2e8f0;border:none;padding:6px 14px;border-radius:4px;cursor:pointer;font-size:12px;transition:all .2s}'
    '.toolbar button:hover{background:#475569}'
    '.toolbar button.active{background:#3b82f6;color:#fff}'
    '.toolbar .spacer{flex:1}'
    '.toolbar .save-btn{background:#10b981;color:#fff;font-weight:600}'
    '.toolbar .save-btn:hover{background:#059669}'
    '.toolbar .print-btn{background:#6366f1;color:#fff}'
    '.toolbar .print-btn:hover{background:#4f46e5}'
    '@media print{.toolbar{display:none!important}body{background:#fff}.resume{margin:0;box-shadow:none;max-width:none}.editable{outline:none!important}}'
    '{CSS_PLACEHOLDER}</style></head><body>'
    '<div class="toolbar">'
    '<span class="brand">Resume Editor</span>'
    '<button onclick="setTheme(\'simple\')" id="btn-simple">\u7b80\u7ea6\u98ce</button>'
    '<button onclick="setTheme(\'business\')" id="btn-business">\u5546\u52a1\u98ce</button>'
    '<button onclick="setTheme(\'tech\')" id="btn-tech">\u79d1\u6280\u98ce</button>'
    '<button onclick="setTheme(\'elegant\')" id="btn-elegant">\u4f18\u96c5\u98ce</button>'
    '<span class="spacer"></span>'
    '<button class="save-btn" onclick="saveHTML()">\u4fdd\u5b58\u4fee\u6539</button>'
    '<button class="print-btn" onclick="window.print()">\u6253\u5370/\u5bfc\u51faPDF</button>'
    '</div>'
    '<div class="resume" style="margin-top:50px" id="resume">'
)

HTML_TAIL = (
    '</div><script>'
    'var currentTheme="{THEME}";'
    'function setTheme(n){document.body.className="theme-"+n;currentTheme=n;'
    'document.querySelectorAll(".toolbar button").forEach(function(b){'
    'if(b.id&&b.id.startsWith("btn-"))b.classList.toggle("active",b.id==="btn-"+n)});'
    'localStorage.setItem("resume-theme",n)}'
    'function saveHTML(){'
    'var h="<!DOCTYPE html>\\n"+document.documentElement.outerHTML;'
    'var blob=new Blob([h],{type:"text/html;charset=utf-8"});'
    'var a=document.createElement("a");a.href=URL.createObjectURL(blob);'
    'a.download="{NAME}_resume.html";a.click();URL.revokeObjectURL(a.href)}'
    'var saved=localStorage.getItem("resume-theme");'
    'if(saved)setTheme(saved);else setTheme("{THEME}");'
    '</script></body></html>'
)

def generate_html(data, theme="simple"):
    css = THEME_MAP.get(theme, SIMPLE_CSS)
    name = _esc(data.get("name", "Resume"))
    html = HTML_HEAD.replace("{CSS_PLACEHOLDER}", css).replace("{name}", name)
    html += _build_header(data)
    # Personal advantages section
    pa = data.get("personal_advantages", "")
    if pa:
        html += '<div class="section"><h2 class="section-title">个人优势</h2><p class="self-eval editable" contenteditable="true">' + _esc(pa) + '</p></div>'
    html += _build_edu(data.get("education", {}))
    html += _build_exp(data.get("experience", []))
    html += _build_skills(data.get("skills", []))
    # Certificates section
    certs = data.get("certificates", [])
    if certs:
        cert_rows = ''.join('<div class="skill-item editable" contenteditable="true">• ' + _esc(c) + '</div>' for c in certs)
        html += '<div class="section"><h2 class="section-title">证书荣誉</h2>' + cert_rows + '</div>'
    html += _build_self_eval(data.get("self_evaluation", ""))
    html += HTML_TAIL.replace("{THEME}", theme).replace("{NAME}", name)
    return html

# --- CLI ---

# --- Compare Command ---
def _parse_raw_sections(text, order):
    sections = {}
    lines = text.split('\n')
    current = None
    buf = []
    for line in lines:
        stripped = line.strip()
        matched = False
        for h in order:
            if h in stripped and len(stripped) < 20:
                if current:
                    sections[current] = buf
                current = h
                buf = []
                matched = True
                break
        if not matched and current:
            if stripped:
                buf.append(stripped)
    if current:
        sections[current] = buf
    return sections

def _extract_opt_sections(data):
    sections = {}
    edu = data.get("education",[])
    if isinstance(edu, dict): edu = [edu]
    edu_lines = []
    for e in edu:
        s = e.get("school","")
        m = e.get("major","")
        d = e.get("degree","")
        p = e.get("period","")
        edu_lines.append("%s | %s | %s | %s" % (s,m,d,p))
        courses = e.get("courses",[])
        if courses:
            edu_lines.append(", ".join(courses))
        honors = e.get("honors","")
        if honors:
            edu_lines.append(honors)
    sections["\u6559\u80b2\u80cc\u666f"] = edu_lines
    for exp_type in ["\u5b9e\u4e60\u7ecf\u5386","\u9879\u76ee\u7ecf\u5386"]:
        exp_lines = []
        for item in data.get("experience",[]):
            if item.get("section","") == exp_type:
                c_val = item.get("company","")
                r = item.get("role","") or item.get("title","")
                p = item.get("period","")
                exp_lines.append("%s | %s | %s" % (c_val,r,p))
                for b in item.get("bullets",[]):
                    lb = b.get("label","")
                    tx = b.get("text","")
                    if lb and tx:
                        exp_lines.append("%s: %s" % (lb,tx))
                    elif tx:
                        exp_lines.append(tx)
        if exp_lines:
            sections[exp_type] = exp_lines
    skills = data.get("skills",[])
    sk_lines = []
    for s in skills:
        lb = s.get("label","")
        tx = s.get("text","")
        if lb and tx:
            sk_lines.append("%s: %s" % (lb,tx))
        elif tx:
            sk_lines.append(tx)
    if sk_lines:
        sections["\u6280\u80fd\u7279\u957f"] = sk_lines
    se = data.get("self_evaluation","")
    if se:
        sections["\u81ea\u6211\u8bc4\u4ef7"] = [se]
    return sections

def generate_comparison(raw_text, optimized_data, name):
    order = ["\u6559\u80b2\u80cc\u666f","\u5b9e\u4e60\u7ecf\u5386","\u9879\u76ee\u7ecf\u5386","\u6280\u80fd\u7279\u957f","\u81ea\u6211\u8bc4\u4ef7"]
    raw_sec = _parse_raw_sections(raw_text, order)
    opt_sec = _extract_opt_sections(optimized_data)
    del_c = mod_c = add_c = same_c = 0
    rows = ""
    for section in order:
        orig = raw_sec.get(section, [])
        opt = opt_sec.get(section, [])
        if not orig and not opt:
            continue
        rows += '<tr class="section-header"><td colspan="2">' + html_mod.escape(section) + '</td></tr>\n'
        max_len = max(len(orig), len(opt))
        for i in range(max_len):
            o = orig[i] if i < len(orig) else ""
            n = opt[i] if i < len(opt) else ""
            if not o and n:
                cls = "add"; add_c += 1
            elif o and not n:
                cls = "del"; del_c += 1
            elif o == n:
                cls = ""; same_c += 1
            else:
                cls = "mod"; mod_c += 1
            rows += '<tr><td class="' + cls + '">' + html_mod.escape(o) + '</td><td class="' + cls + '">' + html_mod.escape(n) + '</td></tr>\n'
    total = del_c + mod_c + add_c + same_c
    h = '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
    h += '<title>' + name + ' - \u7b80\u5386\u4fee\u6539\u5bf9\u6bd4</title>\n<style>\n'
    h += 'body{font-family:"Microsoft YaHei",sans-serif;margin:0;padding:20px;background:#f5f5f5}\n'
    h += '.container{max-width:1400px;margin:0 auto}\n'
    h += 'h1{text-align:center;color:#333;margin-bottom:10px;font-size:22px}\n'
    h += '.legend{text-align:center;margin-bottom:20px;font-size:14px}\n'
    h += '.legend span{margin:0 12px;padding:4px 12px;border-radius:3px;font-weight:600;display:inline-block}\n'
    h += '.legend .del{background:#ffe0e0;color:#c0392b}\n'
    h += '.legend .mod{background:#fff3cd;color:#856404}\n'
    h += '.legend .add{background:#d4edda;color:#155724}\n'
    h += '.legend .same{background:#f0f0f0;color:#666}\n'
    h += '.diff-table{width:100%;border-collapse:collapse;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.1)}\n'
    h += '.diff-table th{background:#2c3e50;color:#fff;padding:10px;font-size:14px;text-align:left}\n'
    h += '.diff-table td{padding:8px 12px;border-bottom:1px solid #eee;font-size:13px;vertical-align:top;line-height:1.6}\n'
    h += '.diff-table tr.section-header td{background:#ecf0f1;font-weight:700;font-size:14px;color:#2c3e50}\n'
    h += '.del{background:#ffe0e0}.mod{background:#fff3cd}.add{background:#d4edda}\n'
    h += '.stats{text-align:center;margin-top:16px;font-size:13px;color:#666}\n'
    h += '.note{text-align:center;margin-top:8px;font-size:12px;color:#999}\n'
    h += '</style>\n</head>\n<body>\n<div class="container">\n'
    h += '<h1>' + name + ' - \u7b80\u5386\u4fee\u6539\u5bf9\u6bd4</h1>\n'
    h += '<div class="legend"><span class="del">\u5220\u9664\u5185\u5bb9</span><span class="mod">\u4fee\u6539\u5185\u5bb9</span><span class="add">\u65b0\u589e\u5185\u5bb9</span><span class="same">\u672a\u53d8\u5316</span></div>\n'
    h += '<table class="diff-table"><thead><tr><th width="48%">\u539f\u7248\uff08\u4f18\u5316\u524d\uff09</th><th width="48%">\u4f18\u5316\u7248\uff08\u4f18\u5316\u540e\uff09</th></tr></thead>\n'
    h += '<tbody>\n' + rows + '</tbody>\n</table>\n'
    h += '<div class="stats">\u5171\u5bf9\u6bd4 ' + str(total) + ' \u4e2a\u6761\u76ee\uff0c' + str(mod_c) + ' \u5904\u4fee\u6539\uff0c' + str(add_c) + ' \u5904\u65b0\u589e\uff0c' + str(del_c) + ' \u5904\u5220\u9664\uff0c' + str(same_c) + ' \u5904\u672a\u53d8\u5316</div>\n'
    h += '</div>\n</body>\n</html>'
    return h

# --- Docx Command ---
def generate_docx(data, output_path):
    try:
        from docx import Document
        from docx.shared import Pt, Inches, Cm, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.enum.table import WD_TABLE_ALIGNMENT
    except ImportError:
        return {"error": "python-docx not installed. Run: pip install python-docx"}
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style.font.size = Pt(10.5)
    style.paragraph_format.space_after = Pt(2)
    style.paragraph_format.line_spacing = 1.15
    # Name
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(data.get("name",""))
    run.bold = True
    run.font.size = Pt(18)
    # Contact
    contact_parts = []
    if data.get("phone"): contact_parts.append(data["phone"])
    if data.get("email"): contact_parts.append(data["email"])
    if data.get("objective"): contact_parts.append(data["objective"])
    if contact_parts:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(" | ".join(contact_parts))
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    # Education
    edu = data.get("education",[])
    if isinstance(edu, dict): edu = [edu]
    if edu:
        p = doc.add_paragraph()
        run = p.add_run("\u6559\u80b2\u80cc\u666f")
        run.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x2c, 0x3e, 0x50)
        p.paragraph_format.space_before = Pt(8)
        for e in edu:
            p = doc.add_paragraph()
            run = p.add_run(e.get("school","") + "  ")
            run.bold = True
            run.font.size = Pt(10.5)
            detail = " | ".join(x for x in [e.get("major",""), e.get("degree","")] if x)
            run = p.add_run(detail)
            run.font.size = Pt(10)
            p.add_run("    " + e.get("period","")).font.size = Pt(9)
            courses = e.get("courses",[])
            if courses:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.5)
                run = p.add_run("\u25cf \u4e3b\u4fee\u8bfe\u7a0b\uff1a" + "\u3001".join(courses))
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
            honors = e.get("honors","")
            if honors:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.5)
                run = p.add_run("\u25cf \u5956\u9879\u8363\u8a89\uff1a" + honors)
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    # Experience
    for item in data.get("experience",[]):
        sec = item.get("section","")
        if sec:
            p = doc.add_paragraph()
            run = p.add_run(sec)
            run.bold = True
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(0x2c, 0x3e, 0x50)
            p.paragraph_format.space_before = Pt(8)
            break
        sec = ""
    seen_sections = set()
    for item in data.get("experience",[]):
        sec = item.get("section","")
        if sec and sec not in seen_sections:
            seen_sections.add(sec)
            p = doc.add_paragraph()
            run = p.add_run(sec)
            run.bold = True
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(0x2c, 0x3e, 0x50)
            p.paragraph_format.space_before = Pt(8)
        p = doc.add_paragraph()
        run = p.add_run(item.get("company","") + "  ")
        run.bold = True
        run.font.size = Pt(10.5)
        role = item.get("role","") or item.get("title","")
        if role:
            run = p.add_run(role)
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
        p.add_run("    " + item.get("period","")).font.size = Pt(9)
        for b in item.get("bullets",[]):
            p = doc.add_paragraph(style='List Bullet')
            lb = b.get("label","")
            tx = b.get("text","")
            if lb and tx:
                run = p.add_run(lb + "\uff1a")
                run.bold = True
                run.font.size = Pt(10)
                p.add_run(tx).font.size = Pt(10)
            elif tx:
                p.add_run(tx).font.size = Pt(10)
    # Skills
    skills = data.get("skills",[])
    if skills:
        p = doc.add_paragraph()
        run = p.add_run("\u6280\u80fd\u7279\u957f")
        run.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x2c, 0x3e, 0x50)
        p.paragraph_format.space_before = Pt(8)
        for s in skills:
            p = doc.add_paragraph()
            lb = s.get("label","")
            tx = s.get("text","")
            if lb and tx:
                run = p.add_run(lb + "\uff1a")
                run.bold = True
                run.font.size = Pt(10)
                p.add_run(tx).font.size = Pt(10)
            elif tx:
                p.add_run(tx).font.size = Pt(10)
    # Self evaluation
    se = data.get("self_evaluation","")
    if se:
        p = doc.add_paragraph()
        run = p.add_run("\u81ea\u6211\u8bc4\u4ef7")
        run.bold = True
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x2c, 0x3e, 0x50)
        p.paragraph_format.space_before = Pt(8)
        p = doc.add_paragraph()
        p.add_run(se).font.size = Pt(10)
    doc.save(output_path)
    return {"status": "success", "output": os.path.abspath(output_path), "size": os.path.getsize(output_path)}


def generate_docx_template(data, output_path):
    """Generate Word document matching the target template style."""
    try:
        from docx import Document
        from docx.shared import Pt, Cm, RGBColor, Emu
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.oxml.ns import qn
    except ImportError:
        return {"error": "python-docx not installed. Run: pip install python-docx"}

    doc = Document()

    # Page setup: A4, zero margins to match template
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(0)
    section.left_margin = Cm(0)
    section.right_margin = Cm(0)

    # Default font
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style.font.size = Pt(9)
    style.paragraph_format.space_after = Pt(1)
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.line_spacing = 1.15
    style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

    def add_section_title(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(14)
        run.font.name = 'KaiTi'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'KaiTi')
        run.font.color.rgb = RGBColor(0x38, 0x89, 0xC9)
        return p

    def add_experience_header(period, name, role):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(period)
        run.bold = True
        run.font.size = Pt(9)
        run.font.name = 'Microsoft YaHei'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        run = p.add_run("    " + name)
        run.bold = True
        run.font.size = Pt(9)
        run.font.name = 'Microsoft YaHei'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        if role:
            tab_stop = Cm(15)
            run = p.add_run("\t" + role)
            run.bold = True
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        return p

    def add_narrative_item(bold_prefix, text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.3)
        run = p.add_run(bold_prefix)
        run.bold = True
        run.font.size = Pt(9)
        run.font.name = 'Microsoft YaHei'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        if text:
            run = p.add_run(text)
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        return p

    def add_process_step(step_num, label, desc):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.3)
        circled = ["\u2460", "\u2461", "\u2462"]
        prefix = (circled[step_num - 1] if step_num <= 3 else str(step_num)) + "\u6b65\u9aa4\uff1a"
        run = p.add_run(prefix)
        run.bold = True
        run.font.size = Pt(9)
        run.font.name = 'Microsoft YaHei'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        if label:
            run = p.add_run(label + "\uff1a")
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        if desc:
            run = p.add_run(desc)
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        return p

    def add_skill_item(label, text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = Cm(0.3)
        run = p.add_run("\u2022 ")
        run.font.size = Pt(9)
        run = p.add_run(label)
        run.bold = True
        run.font.size = Pt(9)
        run.font.name = 'Microsoft YaHei'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        if text:
            run = p.add_run("\uff1a" + text)
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        return p

    # === HEADER: Name ===
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(data.get("name", ""))
    run.bold = True
    run.font.size = Pt(17.5)
    run.font.name = 'Microsoft YaHei'
    run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

    # === Contact info line 1 ===
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    birth = data.get("birth_date", "")
    phone = data.get("phone", "")
    line1 = f"\u51fa\u751f\u5e74\u6708 \uff1a{birth}" if birth else ""
    if phone:
        line1 += "                              \u7535\u8bdd \uff1a" + phone
    if line1:
        run = p.add_run(line1)
        run.font.size = Pt(9)
        run.font.name = 'Microsoft YaHei'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

    # === Contact info line 2 ===
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    birthplace = data.get("birthplace", "")
    email = data.get("email", "")
    line2 = f"\u7c4d       \u8d2f\uff1a{birthplace}" if birthplace else ""
    if email:
        line2 += "                             \u90ae       \u7bb1 \uff1a" + email
    if line2:
        run = p.add_run(line2)
        run.font.size = Pt(9)
        run.font.name = 'Microsoft YaHei'
        run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

    # === Photo (right side) ===
    photo_b64 = data.get("photo_b64", "")
    if photo_b64:
        try:
            import base64, io
            if photo_b64.startswith("data:"):
                photo_b64 = photo_b64.split(",", 1)[1]
            img_data = base64.b64decode(photo_b64)
            img_stream = io.BytesIO(img_data)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            run = p.add_run()
            run.add_picture(img_stream, width=Cm(2.5))
        except:
            pass

    # === Group experience by section ===
    exp_by_section = {}
    for item in data.get("experience", []):
        sec = item.get("section", "\u9879\u76ee\u7ecf\u5386")
        if sec not in exp_by_section:
            exp_by_section[sec] = []
        exp_by_section[sec].append(item)

    # === Education ===
    edu = data.get("education", [])
    if isinstance(edu, dict):
        edu = [edu]
    if edu:
        add_section_title("\u6559\u80b2\u80cc\u666f")
        for e in edu:
            period = e.get("period", "")
            school = e.get("school", "")
            major = e.get("major", "")
            degree = e.get("degree", "")
            courses = e.get("courses", [])
            honors = e.get("honors", "")

            # School header line
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_before = Pt(2)
            run = p.add_run(period)
            run.bold = True
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
            run = p.add_run("    " + school)
            run.bold = True
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
            detail = f"{major}  <{degree}>" if major and degree else major or degree
            if detail:
                run = p.add_run("\t" + detail)
                run.bold = True
                run.font.size = Pt(9)
                run.font.name = 'Microsoft YaHei'
                run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

            if courses:
                add_narrative_item("\u2022 \u4e3b\u4fee\u8bfe\u7a0b\uff1a", "\uff0c".join(courses))
            if honors:
                add_narrative_item("\u2022 \u5956\u9879\u8363\u8a89\uff1a", honors)

    # === Experience sections ===
    section_order = ["\u5de5\u4f5c\u7ecf\u5386", "\u5b9e\u4e60\u7ecf\u5386", "\u9879\u76ee\u7ecf\u5386", "\u6821\u56ed\u7ecf\u5386"]
    all_sections = list(exp_by_section.keys())
    ordered = []
    for s in section_order:
        if s in exp_by_section:
            ordered.append(s)
    for s in all_sections:
        if s not in ordered:
            ordered.append(s)

    for sec_name in ordered:
        items = exp_by_section[sec_name]
        add_section_title(sec_name)
        for item in items:
            period = item.get("period", "")
            company = item.get("company", "")
            role = item.get("role", "") or item.get("title", "")
            add_experience_header(period, company, role)

            # Narrative format (preferred)
            narrative = item.get("narrative")
            if narrative:
                intro = narrative.get("intro", "")
                if intro:
                    add_narrative_item("\u2022 \u9879\u76ee\u7b80\u4ecb\uff1a", intro)

                process = narrative.get("process", [])
                if process:
                    add_narrative_item("\u2022 \u9879\u76ee\u8fc7\u7a0b\uff1a", "")
                    for idx, step in enumerate(process):
                        label = step.get("step", "")
                        desc = step.get("desc", "")
                        add_process_step(idx + 1, label, desc)

                result = narrative.get("result", "")
                if result:
                    add_narrative_item("\u2022 \u9879\u76ee\u6210\u679c\uff1a", result)
            else:
                # Fallback: bullets format
                for b in item.get("bullets", []):
                    lb = b.get("label", "")
                    tx = b.get("text", "")
                    if lb and tx:
                        add_narrative_item(f"\u2022 {lb}\uff1a", tx)
                    elif tx:
                        add_narrative_item("\u2022 ", tx)

    # === Skills ===
    skills = data.get("skills", [])
    if skills:
        add_section_title("\u6280\u80fd\u7279\u957f")
        for s in skills:
            add_skill_item(s.get("label", ""), s.get("text", ""))


    # === Certificates ===
    certs = data.get("certificates", [])
    if certs:
        add_section_title("\u8bc1\u4e66\u8363\u8a89")
        for c in certs:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.3)
            run = p.add_run("\u2022 " + str(c))
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

    # === Self evaluation ===
    se = data.get("self_evaluation", "")
    if se:
        add_section_title("\u81ea\u6211\u8bc4\u4ef7")
        if isinstance(se, list):
            for item in se:
                if isinstance(item, dict):
                    add_skill_item(item.get("label", ""), item.get("text", ""))
                else:
                    p = doc.add_paragraph()
                    p.paragraph_format.left_indent = Cm(0.3)
                    run = p.add_run("\u2022 " + str(item))
                    run.font.size = Pt(9)
                    run.font.name = 'Microsoft YaHei'
                    run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
        else:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.3)
            run = p.add_run(str(se))
            run.font.size = Pt(9)
            run.font.name = 'Microsoft YaHei'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')

    doc.save(output_path)
    return {"status": "success", "output": os.path.abspath(output_path), "size": os.path.getsize(output_path)}
REQUIRED_FIELDS = {
    "name": "str", "phone": "str", "email": "str", "objective": "str",
}
OPTIONAL_FIELDS = {
    "photo": "str", "photo_b64": "str", "photo_path": "str", "avatar": "str", "headshot": "str", "theme": "str",
    "self_evaluation": "str",
}
LIST_FIELDS = {"experience": "list", "skills": "list"}
EDU_FIELDS = {"education": "dict_or_list"}
FORBIDDEN_SECTION_NAMES = {
    "\u9879\u76ee\u7ecf\u9a8c": "\u9879\u76ee\u7ecf\u5386",
    "\u4e13\u4e1a\u6280\u80fd": "\u6280\u80fd\u7279\u957f",
    "\u8d44\u683c\u8bc1\u4e66": "\u8bc1\u4e66\u8363\u8a89",
    "\u5c97\u4f4d\u6280\u80fd": "\u6280\u80fd\u7279\u957f",
    "\u6280\u672f\u6808": "\u6280\u80fd\u7279\u957f",
    "\u5f00\u6e90\u8d21\u732e": "\u9879\u76ee\u7ecf\u5386",
    "\u4e2a\u4eba\u7b80\u4ecb": "\u81ea\u6211\u8bc4\u4ef7",
    "\u4f5c\u54c1\u96c6": "\u9879\u76ee\u7ecf\u5386",
    "\u83b7\u5956\u7ecf\u5386": "\u8bc1\u4e66\u8363\u8a89",
}
ALLOWED_EXPERIENCE_SECTIONS = {
    "\u5de5\u4f5c\u7ecf\u5386",
    "\u5b9e\u4e60\u7ecf\u5386",
    "\u9879\u76ee\u7ecf\u5386",
    "\u6821\u56ed\u7ecf\u5386",
    "\u7ecf\u5386",
}
FORBIDDEN_TOP_LEVEL_KEYS = {
    "professional_skills": "\u6280\u80fd\u7279\u957f -> skills",
    "qualification_certificates": "\u8bc1\u4e66\u8363\u8a89 -> certificates",
    "work_experience": "\u5b9e\u4e60\u7ecf\u5386 -> experience",
    "project_experience": "\u9879\u76ee\u7ecf\u5386 -> experience",
}

def validate_json(data):
    errors = []
    warnings = []
    # Enforce the target template content contract before any output is generated.
    for key, expected in FORBIDDEN_TOP_LEVEL_KEYS.items():
        if key in data:
            errors.append({"field": key, "issue": "forbidden legacy key", "expected": expected})
    # Check required fields (name/objective are hard required; phone/email soft required = warning)
    HARD_REQUIRED = {"name", "objective"}
    for field, typ in REQUIRED_FIELDS.items():
        val = data.get(field, "")
        if not val or (isinstance(val, str) and not val.strip()):
            if field in HARD_REQUIRED:
                errors.append({"field": field, "issue": "missing or empty", "expected": typ})
            else:
                warnings.append({"field": field, "issue": "empty (recommended for contact)"})
        elif not isinstance(val, str):
            errors.append({"field": field, "issue": f"expected str, got {type(val).__name__}"})
    # Check list fields
    for field, typ in LIST_FIELDS.items():
        val = data.get(field)
        if val is None:
            errors.append({"field": field, "issue": "missing", "expected": typ})
        elif not isinstance(val, list):
            errors.append({"field": field, "issue": f"expected list, got {type(val).__name__}"})
        elif len(val) == 0:
            warnings.append({"field": field, "issue": "empty list"})
        else:
            for i, item in enumerate(val):
                if not isinstance(item, dict):
                    errors.append({"field": f"{field}[{i}]", "issue": "expected object"})
                elif field == "experience":
                    for req in ("section", "company"):
                        if not item.get(req):
                            warnings.append({"field": f"{field}[{i}].{req}", "issue": "missing"})
                    section_name = item.get("section", "")
                    if section_name in FORBIDDEN_SECTION_NAMES:
                        errors.append({
                            "field": f"{field}[{i}].section",
                            "issue": "forbidden legacy section name",
                            "value": section_name,
                            "expected": FORBIDDEN_SECTION_NAMES[section_name],
                        })
                    elif section_name and section_name not in ALLOWED_EXPERIENCE_SECTIONS:
                        warnings.append({
                            "field": f"{field}[{i}].section",
                            "issue": "non-standard section name; target template expects 工作经历/实习经历/项目经历/校园经历",
                            "value": section_name,
                        })
                    # Accept either bullets or narrative
                    has_bullets = bool(item.get("bullets"))
                    has_narrative = bool(item.get("narrative"))
                    if not has_bullets and not has_narrative:
                        warnings.append({"field": f"{field}[{i}]", "issue": "missing both bullets and narrative"})
                    if has_bullets:
                        bullets = item.get("bullets", [])
                        if isinstance(bullets, list):
                            for j, b in enumerate(bullets):
                                if isinstance(b, dict) and not b.get("text"):
                                    warnings.append({"field": f"{field}[{i}].bullets[{j}].text", "issue": "empty text"})
                    if has_narrative:
                        narrative = item.get("narrative", {})
                        if isinstance(narrative, dict):
                            if section_name != "\u9879\u76ee\u7ecf\u5386":
                                errors.append({"field": f"{field}[{i}].narrative", "issue": "narrative is only allowed for 项目经历"})
                            if not narrative.get("intro"):
                                errors.append({"field": f"{field}[{i}].narrative.intro", "issue": "missing required project intro"})
                            process = narrative.get("process", [])
                            if not isinstance(process, list) or len(process) < 3:
                                errors.append({"field": f"{field}[{i}].narrative.process", "issue": "项目经历 requires at least 3 process steps"})
                            else:
                                for j, step in enumerate(process[:3]):
                                    if not isinstance(step, dict):
                                        errors.append({"field": f"{field}[{i}].narrative.process[{j}]", "issue": "expected object with step/desc"})
                                    elif not (step.get("step") or step.get("desc")):
                                        errors.append({"field": f"{field}[{i}].narrative.process[{j}]", "issue": "missing step and desc"})
                            if not narrative.get("result"):
                                errors.append({"field": f"{field}[{i}].narrative.result", "issue": "missing required project result"})
                        else:
                            errors.append({"field": f"{field}[{i}].narrative", "issue": "expected object"})
    # Check education
    edu = data.get("education")
    if edu is None:
        errors.append({"field": "education", "issue": "missing"})
    elif isinstance(edu, dict):
        for req in ("school", "major", "period"):
            if not edu.get(req):
                warnings.append({"field": f"education.{req}", "issue": "missing"})
    elif isinstance(edu, list):
        for i, e in enumerate(edu):
            if isinstance(e, dict):
                for req in ("school", "major", "period"):
                    if not e.get(req):
                        warnings.append({"field": f"education[{i}].{req}", "issue": "missing"})
    else:
        errors.append({"field": "education", "issue": f"expected dict or list, got {type(edu).__name__}"})
    # Check optional fields
    for field in OPTIONAL_FIELDS:
        val = data.get(field)
        if val is not None and isinstance(val, str) and ("\u201c" in val or "\u201d" in val or "\u2018" in val or "\u2019" in val):
            warnings.append({"field": field, "issue": "contains Chinese quotes, may cause JSON issues"})
    # Check photo_b64
    photo_b64 = data.get("photo_b64", "")
    if photo_b64 and not photo_b64.startswith("data:image"):
        warnings.append({"field": "photo_b64", "issue": "should start with data:image"})
    valid = len(errors) == 0
    return {"valid": valid, "errors": errors, "warnings": warnings}

# --- Auto Command (read → build → compare) ---
def auto_pipeline(resume_file, output_dir, theme="simple"):
    results = {"read": None, "validate": None, "build": None, "compare": None}
    # Step 1: Read
    r = read_resume(resume_file)
    results["read"] = r
    if r.get("error") or r.get("status") != "success":
        return {"status": "error", "step": "read", "results": results}
    name = r.get("name", "Resume")
    # Save raw text
    ts = _timestamp()
    raw_path = os.path.join(output_dir, "draft", f"{name}_raw_{ts}.txt")
    os.makedirs(os.path.dirname(os.path.abspath(raw_path)), exist_ok=True)
    with open(raw_path, "w", encoding="utf-8") as f:
        f.write(r.get("text", ""))
    results["raw_path"] = raw_path
    return {"status": "success", "step": "read_done", "name": name, "raw_path": raw_path, "results": results}

def build_from_json(json_path, output_dir, theme=None):
    with open(json_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    # Validate first
    vr = validate_json(data)
    if not vr["valid"]:
        return {"status": "error", "step": "validate", "validation": vr}
    # Override theme if specified
    if theme:
        data["theme"] = theme
    actual_theme = data.get("theme", "simple")
    name = data.get("name", "Resume")
    # Build HTML
    h = generate_html(data, actual_theme)
    ts = _timestamp()
    html_path = os.path.join(output_dir, "final", f"{name}_resume_{actual_theme}_{ts}.html")
    os.makedirs(os.path.dirname(os.path.abspath(html_path)), exist_ok=True)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(h)
    return {"status": "success", "html_path": html_path, "validation": vr, "timestamp": ts}

def compare_from_files(raw_path, json_path, name, output_dir):
    with open(raw_path, "r", encoding="utf-8") as f:
        raw_t = f.read()
    with open(json_path, "r", encoding="utf-8-sig") as f:
        opt_d = json.load(f)
    h = generate_comparison(raw_t, opt_d, name)
    ts = _timestamp()
    comp_path = os.path.join(output_dir, "final", f"{name}_compare_{ts}.html")
    os.makedirs(os.path.dirname(os.path.abspath(comp_path)), exist_ok=True)
    with open(comp_path, "w", encoding="utf-8") as f:
        f.write(h)
    return {"status": "success", "compare_path": comp_path, "timestamp": ts}


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "usage: read|build|build-all|compare|docx|docx-template|validate|auto|build-auto"}, ensure_ascii=False))
        return 1
    cmd = sys.argv[1]
    if cmd == "read":
        if len(sys.argv) < 3:
            print(json.dumps({"error": "provide file"}, ensure_ascii=False))
            return 1
        r = read_resume(sys.argv[2])
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0 if r.get("status") == "success" else 1
    elif cmd == "build":
        if len(sys.argv) < 4:
            print(json.dumps({"error": "usage: build <json> <out>"}, ensure_ascii=False))
            return 1
        jp, op = sys.argv[2], sys.argv[3]
        if not os.path.isfile(jp):
            print(json.dumps({"error": "Not found: " + jp}, ensure_ascii=False))
            return 1
        with open(jp, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        vr = validate_json(data)
        if not vr["valid"]:
            print(json.dumps({"error": "JSON validation failed", "validation": vr}, ensure_ascii=False, indent=2))
            return 1
        theme = data.get("theme", "simple")
        h = generate_html(data, theme)
        ts = _timestamp()
        base, ext = os.path.splitext(op)
        op = base + "_" + ts + ext
        os.makedirs(os.path.dirname(os.path.abspath(op)) or "output", exist_ok=True)
        with open(op, "w", encoding="utf-8") as f:
            f.write(h)
        print(json.dumps({"status": "success", "output": os.path.abspath(op), "size": len(h), "timestamp": ts}, ensure_ascii=False, indent=2))
        return 0
    elif cmd == "build-all":
        if len(sys.argv) < 4:
            print(json.dumps({"error": "usage: build-all <json> <out_dir>"}, ensure_ascii=False))
            return 1
        jp, out_dir = sys.argv[2], sys.argv[3]
        if not os.path.isfile(jp):
            print(json.dumps({"error": "Not found: " + jp}, ensure_ascii=False))
            return 1
        with open(jp, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        vr = validate_json(data)
        if not vr["valid"]:
            print(json.dumps({"error": "JSON validation failed", "validation": vr}, ensure_ascii=False, indent=2))
            return 1
        os.makedirs(out_dir, exist_ok=True)
        name = data.get("name", "Resume")
        safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in name).strip("_") or "Resume"
        outputs = {}
        for theme_name in ["simple", "business", "tech", "elegant"]:
            data_for_theme = dict(data)
            data_for_theme["theme"] = theme_name
            html_text = generate_html(data_for_theme, theme_name)
            path = os.path.join(out_dir, f"{safe_name}_preview_{theme_name}.html")
            with open(path, "w", encoding="utf-8") as f:
                f.write(html_text)
            outputs[theme_name] = os.path.abspath(path)
        print(json.dumps({"status": "success", "outputs": outputs, "validation": vr}, ensure_ascii=False, indent=2))
        return 0
    elif cmd == "compare":
        if len(sys.argv) < 5:
            print(json.dumps({"error": "usage: compare <raw_file> <opt_json> <out_html> <name>"}, ensure_ascii=False))
            return 1
        raw_f, opt_f, out_h = sys.argv[2], sys.argv[3], sys.argv[4]
        nm = sys.argv[5] if len(sys.argv) > 5 else "Resume"
        with open(raw_f, "r", encoding="utf-8") as f:
            raw_t = f.read()
        with open(opt_f, "r", encoding="utf-8-sig") as f:
            opt_d = json.load(f)
        h = generate_comparison(raw_t, opt_d, nm)
        ts2 = _timestamp()
        base2, ext2 = os.path.splitext(out_h)
        out_h = base2 + "_" + ts2 + ext2
        os.makedirs(os.path.dirname(os.path.abspath(out_h)) or "output", exist_ok=True)
        with open(out_h, "w", encoding="utf-8") as f:
            f.write(h)
        print(json.dumps({"status": "success", "output": os.path.abspath(out_h), "size": len(h), "timestamp": ts2}, ensure_ascii=False, indent=2))
        return 0
    elif cmd == "docx":
        if len(sys.argv) < 4:
            print(json.dumps({"error": "usage: docx <json> <out_docx>"}, ensure_ascii=False))
            return 1
        jp, op = sys.argv[2], sys.argv[3]
        if not os.path.isfile(jp):
            print(json.dumps({"error": "Not found: " + jp}, ensure_ascii=False))
            return 1
        with open(jp, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        ts3 = _timestamp()
        base3, ext3 = os.path.splitext(op)
        op = base3 + "_" + ts3 + ext3
        result = generate_docx(data, op)
        result["timestamp"] = ts3
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get("status") == "success" else 1
    elif cmd == "docx-template":
        if len(sys.argv) < 4:
            print(json.dumps({"error": "usage: docx-template <json> <out_docx>"}, ensure_ascii=False))
            return 1
        jp, op = sys.argv[2], sys.argv[3]
        if not os.path.isfile(jp):
            print(json.dumps({"error": "Not found: " + jp}, ensure_ascii=False))
            return 1
        with open(jp, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        ts3 = _timestamp()
        base3, ext3 = os.path.splitext(op)
        op = base3 + "_template_" + ts3 + ext3
        result = generate_docx_template(data, op)
        result["timestamp"] = ts3
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get("status") == "success" else 1
    elif cmd == "validate":
        if len(sys.argv) < 3:
            print(json.dumps({"error": "usage: validate <json_file>"}, ensure_ascii=False))
            return 1
        jp = sys.argv[2]
        if not os.path.isfile(jp):
            print(json.dumps({"error": "Not found: " + jp}, ensure_ascii=False))
            return 1
        try:
            with open(jp, "r", encoding="utf-8-sig") as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            print(json.dumps({"valid": False, "errors": [{"field": "__root__", "issue": f"JSON parse error: {e.msg}", "line": e.lineno, "col": e.colno}], "warnings": []}, ensure_ascii=False, indent=2))
            return 1
        result = validate_json(data)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["valid"] else 1
    elif cmd == "auto":
        if len(sys.argv) < 4:
            print(json.dumps({"error": "usage: auto <resume_file> <output_dir> [--theme <theme>]"}, ensure_ascii=False))
            return 1
        resume_file = sys.argv[2]
        output_dir = sys.argv[3]
        theme = "simple"
        if "--theme" in sys.argv:
            idx = sys.argv.index("--theme")
            if idx + 1 < len(sys.argv):
                theme = sys.argv[idx + 1]
        # Step 1: Read resume
        r = read_resume(resume_file)
        if r.get("error") or r.get("status") != "success":
            print(json.dumps({"error": f"read failed: {r.get('error', 'unknown')}", "results": {"read": r}}, ensure_ascii=False, indent=2))
            return 1
        name = r.get("name", "Resume")
        # Save raw text
        ts = _timestamp()
        draft_dir = os.path.join(output_dir, "draft")
        os.makedirs(draft_dir, exist_ok=True)
        raw_path = os.path.join(draft_dir, f"{name}_raw_{ts}.txt")
        with open(raw_path, "w", encoding="utf-8") as f:
            f.write(r.get("text", ""))
        # Save read result as JSON for reference
        read_json_path = os.path.join(draft_dir, f"{name}_read_{ts}.json")
        with open(read_json_path, "w", encoding="utf-8") as f:
            json.dump(r, f, ensure_ascii=False, indent=2)
        print(json.dumps({
            "status": "read_done",
            "name": name,
            "raw_path": os.path.abspath(raw_path),
            "read_json": os.path.abspath(read_json_path),
            "text_preview": r.get("text", "")[:200],
            "has_photo": bool(r.get("photo_b64")),
            "photo_b64_preview": (r.get("photo_b64", "")[:60] + "...") if r.get("photo_b64") else "",
            "next": f"Write optimized JSON to {draft_dir}/{name}_optimized_<ts>.json, then run: python scripts/generate_resume.py build <json> <output_dir>/final/{name}_resume.html --theme {theme}"
        }, ensure_ascii=False, indent=2))
        return 0
    elif cmd == "build-auto":
        if len(sys.argv) < 4:
            print(json.dumps({"error": "usage: build-auto <json_file> <output_dir> [--theme <theme>]"}, ensure_ascii=False))
            return 1
        jp, output_dir = sys.argv[2], sys.argv[3]
        theme = None
        if "--theme" in sys.argv:
            idx = sys.argv.index("--theme")
            if idx + 1 < len(sys.argv):
                theme = sys.argv[idx + 1]
        if not os.path.isfile(jp):
            print(json.dumps({"error": "Not found: " + jp}, ensure_ascii=False))
            return 1
        # Build HTML
        with open(jp, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
        vr = validate_json(data)
        if not vr["valid"]:
            print(json.dumps({"error": "JSON validation failed", "validation": vr}, ensure_ascii=False, indent=2))
            return 1
        if theme:
            data["theme"] = theme
        actual_theme = data.get("theme", "simple")
        name = data.get("name", "Resume")
        h = generate_html(data, actual_theme)
        ts = _timestamp()
        final_dir = os.path.join(output_dir, "final")
        os.makedirs(final_dir, exist_ok=True)
        html_path = os.path.join(final_dir, f"{name}_resume_{actual_theme}_{ts}.html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(h)
        # Auto-compare if raw text exists
        draft_dir = os.path.join(output_dir, "draft")
        raw_files = [f for f in os.listdir(draft_dir) if f.startswith(name) and f.endswith(".txt")] if os.path.isdir(draft_dir) else []
        compare_path = None
        if raw_files:
            raw_path = os.path.join(draft_dir, sorted(raw_files)[-1])
            comp_path = os.path.join(final_dir, f"{name}_compare_{ts}.html")
            with open(raw_path, "r", encoding="utf-8") as f:
                raw_t = f.read()
            ch = generate_comparison(raw_t, data, name)
            with open(comp_path, "w", encoding="utf-8") as f:
                f.write(ch)
            compare_path = os.path.abspath(comp_path)
        result = {
            "status": "success",
            "html_path": os.path.abspath(html_path),
            "compare_path": compare_path,
            "validation": vr,
            "timestamp": ts,
            "theme": actual_theme
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    else:
        print(json.dumps({"error": "unknown: " + cmd}, ensure_ascii=False))
        return 1

if __name__ == "__main__":
    sys.exit(main())
