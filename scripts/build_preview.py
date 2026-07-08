#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build self-contained preview HTML files with embedded JSON data."""
import argparse
import base64
import copy
import json
import mimetypes
import os
import re
import sys

THEME_NAMES = {"simple": "\u7b80\u7ea6", "business": "\u5546\u52a1", "tech": "\u79d1\u6280", "elegant": "\u4f18\u96c5"}
PHOTO_FIELDS = ("photo_b64", "photo", "photo_path", "avatar", "headshot")
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
FORBIDDEN_SECTION_NAMES = {
    "\u5de5\u4f5c\u7ecf\u5386": "\u5b9e\u4e60\u7ecf\u5386",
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

def _is_data_image(value):
    return isinstance(value, str) and value.strip().lower().startswith("data:image/")

def _looks_like_url(value):
    return isinstance(value, str) and re.match(r"^(https?:)?//", value.strip(), re.I)

def _resolve_photo_path(value, json_path):
    if not isinstance(value, str):
        return None
    raw = os.path.expandvars(value.strip().strip('"'))
    if not raw or _is_data_image(raw) or _looks_like_url(raw):
        return None
    normalized = raw.replace("\\", os.sep)
    candidates = [normalized]
    if not os.path.isabs(normalized):
        candidates.insert(0, os.path.join(os.path.dirname(os.path.abspath(json_path)), normalized))
    for candidate in candidates:
        fp = os.path.abspath(candidate)
        if os.path.isfile(fp) and os.path.splitext(fp)[1].lower() in IMAGE_EXTS:
            return fp
    return None

def _image_to_data_uri(fp):
    mime = mimetypes.guess_type(fp)[0] or "image/jpeg"
    with open(fp, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return "data:" + mime + ";base64," + encoded

def embed_photo_data(data, json_path):
    result = copy.deepcopy(data)
    if _is_data_image(result.get("photo_b64", "")):
        return result
    for field in PHOTO_FIELDS:
        value = result.get(field)
        if _is_data_image(value):
            result["photo_b64"] = value.strip()
            return result
        fp = _resolve_photo_path(value, json_path)
        if fp:
            result["photo_b64"] = _image_to_data_uri(fp)
            result["photo_source"] = fp
            return result
    return result

def validate_content_contract(data):
    errors = []
    for i, item in enumerate(data.get("experience", []) or []):
        if not isinstance(item, dict):
            errors.append(f"experience[{i}] must be an object")
            continue
        section = item.get("section", "")
        if section in FORBIDDEN_SECTION_NAMES:
            errors.append(f"experience[{i}].section uses forbidden legacy name {section}; use {FORBIDDEN_SECTION_NAMES[section]}")
        narrative = item.get("narrative")
        if narrative:
            if section != "\u9879\u76ee\u7ecf\u5386":
                errors.append(f"experience[{i}].narrative is only allowed for 项目经历")
            if not isinstance(narrative, dict):
                errors.append(f"experience[{i}].narrative must be an object")
                continue
            if not narrative.get("intro"):
                errors.append(f"experience[{i}].narrative.intro is required")
            process = narrative.get("process", [])
            if not isinstance(process, list) or len(process) < 3:
                errors.append(f"experience[{i}].narrative.process requires at least 3 steps")
            if not narrative.get("result"):
                errors.append(f"experience[{i}].narrative.result is required")
    return errors

def build_preview(json_path, template_path, output_dir, base_name=None, themes=None):
    if themes is None:
        themes = list(THEME_NAMES.keys())
    with open(json_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    contract_errors = validate_content_contract(data)
    if contract_errors:
        raise ValueError("Content template contract failed: " + "; ".join(contract_errors))
    data = embed_photo_data(data, json_path)
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    data_js = json.dumps(data, ensure_ascii=False)
    if not base_name:
        base_name = data.get("name", "resume")
    safe_name = re.sub(r'[^a-zA-Z0-9_]', '', base_name.replace(' ', '_'))
    if not safe_name:
        safe_name = "resume"
    os.makedirs(output_dir, exist_ok=True)
    results = []

    for theme in themes:
        html = template
        # Replace URLSearchParams/fetch/else block with inline render.
        marker = "const p=new URLSearchParams(location.search);"
        idx_s = html.find(marker)
        if idx_s >= 0:
            script_end = html.find("</script>", idx_s)
            new_block = "try{render(" + data_js + ")}catch(e){console.error(e)}\n"
            html = html[:idx_s] + new_block + html[script_end:]
        # Set body class
        html = html.replace('body class="theme-simple"', 'body class="theme-' + theme + '"')
        # Fix active button state for static preview pages.
        html = re.sub(r'(<button class="theme-btn)(?: active)?(" onclick="setTheme\(\'[a-z]+\'\)" id="btn-[a-z]+")', r'\1\2', html)
        html = re.sub(r'(<button class="theme-btn[^"]*" onclick="setTheme\(\'[a-z]+\'\)" id="btn-[a-z]+"[^>]*aria-pressed=")(true|false)(")', r'\1false\3', html)
        for t in THEME_NAMES:
            if t == theme:
                html = html.replace('class="theme-btn" onclick="setTheme(\'' + t + '\')" id="btn-' + t + '"',
                                    'class="theme-btn active" onclick="setTheme(\'' + t + '\')" id="btn-' + t + '"')
                html = re.sub(r'(id="btn-' + re.escape(t) + r'"[^>]*aria-pressed=")false(")', r'\1true\2', html)
        out_path = os.path.join(output_dir, safe_name + "_preview_" + theme + ".html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        results.append(out_path)
        sys.stdout.buffer.write(("OK: " + out_path + "\n").encode("utf-8"))
    comparison_template = os.path.join(os.path.dirname(os.path.abspath(template_path)), "comparison.html")
    if os.path.isfile(comparison_template):
        with open(comparison_template, "r", encoding="utf-8") as f:
            comparison_html = f.read()
        comparison_html = comparison_html.replace("const embeddedData=null;", "const embeddedData=" + data_js + ";")
        comparison_path = os.path.join(output_dir, safe_name + "_comparison.html")
        with open(comparison_path, "w", encoding="utf-8") as f:
            f.write(comparison_html)
        results.append(comparison_path)
        sys.stdout.buffer.write(("OK: " + comparison_path + "\n").encode("utf-8"))
    return results

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("json_path")
    parser.add_argument("template_path")
    parser.add_argument("output_dir")
    parser.add_argument("--base-name", default=None)
    parser.add_argument("--themes", default="simple,business,tech,elegant")
    args = parser.parse_args()
    themes = [t.strip() for t in args.themes.split(",") if t.strip()]
    build_preview(args.json_path, args.template_path, args.output_dir, args.base_name, themes)

if __name__ == "__main__":
    main()
