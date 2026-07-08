#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verify the resume optimizer skill workflow and generated preview contract."""
import argparse
import json
import os
import re
import subprocess
import sys


THEMES = ("simple", "business", "tech", "elegant")
LEGACY_DEMO_SLUG = "cai" + "huan" + "huan"
REQUIRED_REFERENCE_FILES = (
    "template-schema.md",
    "jd-analysis-rules.md",
    "audit-checklist.md",
    "red-flags.md",
    "value-extraction.md",
    "star-rewrite-guide.md",
)
REQUIRED_PREVIEW_STRINGS = (
    'contenteditable="true"',
    "section-delete",
    "triggerPhotoUpload",
    "addEditableSection",
    "cacheEditedResume",
    "saveEditedResume",
    "printResume",
    "resume-action",
)
REQUIRED_PROJECT_STRINGS = (
    "项目简介",
    "项目过程",
    "项目成果",
    "nums=['①','②','③'",
    "+'步骤：</strong>'",
)
REQUIRED_INDEX_STRINGS = (
    'iframe id="resume-iframe"',
    "demo_preview_",
    "demo_comparison.html",
    "postMessage",
)
REQUIRED_COMPARISON_STRINGS = (
    "信息缺口与待确认",
    "证据链检查",
    "missing_info",
    "evidence_notes",
    "optimization_notes",
)
FORBIDDEN_ANYWHERE = (
    LEGACY_DEMO_SLUG + "_preview",
    LEGACY_DEMO_SLUG + "_comparison",
    "window.open",
    'id="insights"',
)
FORBIDDEN_SECTION_NAMES = {
    "项目经验",
    "专业技能",
    "资格证书",
    "岗位技能",
    "技术栈",
    "开源贡献",
    "个人简介",
    "作品集",
    "获奖经历",
}


def skill_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))


def read_text(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return f.read()


def load_json(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)


def run(cmd, cwd):
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def add(ok, errors, condition, message):
    if not condition:
        errors.append(message)


def validate_resume_json(root, resume_json, errors):
    code, stdout, stderr = run([sys.executable, "scripts/generate_resume.py", "validate", resume_json], root)
    add(True, errors, code == 0, "generate_resume.py validate failed: " + (stdout or stderr))
    try:
        result = json.loads(stdout)
    except Exception:
        errors.append("generate_resume.py validate did not return JSON")
        return
    add(True, errors, result.get("valid") is True, "resume JSON is invalid: " + json.dumps(result, ensure_ascii=False))


def verify_json_content(root, resume_json, errors):
    data = load_json(os.path.join(root, resume_json))
    for i, item in enumerate(data.get("experience", []) or []):
        if not isinstance(item, dict):
            errors.append(f"experience[{i}] must be an object")
            continue
        section = item.get("section", "")
        if section in FORBIDDEN_SECTION_NAMES:
            errors.append(f"experience[{i}].section uses forbidden legacy name: {section}")
        narrative = item.get("narrative")
        if narrative:
            add(True, errors, section == "项目经历", f"experience[{i}].narrative is only allowed for 项目经历")
            add(True, errors, bool(narrative.get("intro")), f"experience[{i}].narrative.intro is required")
            process = narrative.get("process", [])
            add(True, errors, isinstance(process, list) and len(process) >= 3, f"experience[{i}].narrative.process requires at least 3 steps")
            add(True, errors, bool(narrative.get("result")), f"experience[{i}].narrative.result is required")


def has_project_narrative(root, resume_json):
    data = load_json(os.path.join(root, resume_json))
    for item in data.get("experience", []) or []:
        if isinstance(item, dict) and item.get("section") == "项目经历" and item.get("narrative"):
            return True
    return False


def verify_static_files(root, base_name, output_dir, errors, require_project_strings=False):
    landing_dir = os.path.join(root, output_dir)
    index_path = os.path.join(landing_dir, "index.html")
    resume_path = os.path.join(landing_dir, "resume.html")
    comparison_template = os.path.join(landing_dir, "comparison.html")
    for path in (index_path, resume_path, comparison_template):
        add(True, errors, os.path.isfile(path), f"required template missing: {path}")
    if os.path.isfile(index_path):
        index = read_text(index_path)
        for needle in REQUIRED_INDEX_STRINGS:
            add(True, errors, needle in index, f"index.html missing {needle}")
        for forbidden in FORBIDDEN_ANYWHERE:
            add(True, errors, forbidden not in index, f"index.html contains forbidden string {forbidden}")
    for theme in THEMES:
        preview = os.path.join(landing_dir, f"{base_name}_preview_{theme}.html")
        add(True, errors, os.path.isfile(preview), f"missing generated preview: {preview}")
        if os.path.isfile(preview):
            html = read_text(preview)
            for needle in REQUIRED_PREVIEW_STRINGS:
                add(True, errors, needle in html, f"{os.path.basename(preview)} missing {needle}")
            if require_project_strings:
                for needle in REQUIRED_PROJECT_STRINGS:
                    add(True, errors, needle in html, f"{os.path.basename(preview)} missing project string {needle}")
            for forbidden in FORBIDDEN_ANYWHERE:
                add(True, errors, forbidden not in html, f"{os.path.basename(preview)} contains forbidden string {forbidden}")
    comparison = os.path.join(landing_dir, f"{base_name}_comparison.html")
    add(True, errors, os.path.isfile(comparison), f"missing generated comparison: {comparison}")
    if os.path.isfile(comparison):
        html = read_text(comparison)
        add(True, errors, "const embeddedData=" in html, f"{os.path.basename(comparison)} missing embedded data")
        add(True, errors, "下一步" in html, f"{os.path.basename(comparison)} missing next-step analysis")
        for needle in REQUIRED_COMPARISON_STRINGS:
            add(True, errors, needle in html, f"{os.path.basename(comparison)} missing comparison audit string {needle}")


def verify_reference_files(root, errors):
    references_dir = os.path.join(root, "references")
    for filename in REQUIRED_REFERENCE_FILES:
        path = os.path.join(references_dir, filename)
        add(True, errors, os.path.isfile(path), f"required optimization reference missing: references/{filename}")


def verify_no_legacy_artifacts(root, errors):
    allowed_parts = {
        os.path.join("examples", ""),
        os.path.join("skills", "landing", "demo_preview_"),
        os.path.join("skills", "landing", "demo_comparison.html"),
    }
    bad_tokens = (LEGACY_DEMO_SLUG, "extracted_raw", "extracted_photo", "output/final")
    for dirpath, dirnames, filenames in os.walk(root):
        if ".git" in dirnames:
            dirnames.remove(".git")
        if "__pycache__" in dirnames:
            dirnames.remove("__pycache__")
        for filename in filenames:
            path = os.path.join(dirpath, filename)
            rel = os.path.relpath(path, root).replace("\\", "/")
            rel_os = os.path.relpath(path, root)
            if rel_os == os.path.join("scripts", "verify_skill.py"):
                continue
            if rel_os.startswith("examples" + os.sep):
                continue
            if rel_os.startswith(os.path.join("skills", "landing", "demo_preview_")):
                continue
            if rel_os == os.path.join("skills", "landing", "demo_comparison.html"):
                continue
            if filename.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".pyc")):
                continue
            try:
                text = read_text(path)
            except UnicodeDecodeError:
                continue
            for token in bad_tokens:
                if token in text or token in rel:
                    errors.append(f"legacy artifact token {token!r} found in {rel}")


def verify_inline_scripts(root, output_dir, base_name, errors):
    landing_dir = os.path.join(root, output_dir)
    files = [
        "index.html",
        "resume.html",
        "comparison.html",
        f"{base_name}_preview_simple.html",
        f"{base_name}_preview_business.html",
        f"{base_name}_preview_tech.html",
        f"{base_name}_preview_elegant.html",
        f"{base_name}_comparison.html",
    ]
    node = "node"
    checks = []
    for filename in files:
        path = os.path.join(landing_dir, filename)
        if os.path.isfile(path):
            checks.append(path)
    script = r"""
const fs = require('fs');
const failures = [];
for (const file of process.argv.slice(1)) {
  const html = fs.readFileSync(file, 'utf8');
  const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/gi)].map(m => m[1]);
  scripts.forEach((script, index) => {
    try { new Function(script); }
    catch (error) { failures.push(`${file} script ${index + 1}: ${error.message}`); }
  });
}
if (failures.length) { console.log(failures.join('\n')); process.exit(1); }
"""
    code, stdout, stderr = run([node, "-e", script, *checks], root)
    if code != 0:
        errors.append("inline script parse failed: " + (stdout or stderr))


def main():
    parser = argparse.ArgumentParser(description="Verify resume optimizer skill workflow outputs.")
    parser.add_argument("--resume-json", default=os.path.join("examples", "demo_resume.json"))
    parser.add_argument("--base-name", default="demo")
    parser.add_argument("--output-dir", default=os.path.join("skills", "landing"))
    parser.add_argument("--skip-node", action="store_true", help="Skip inline JavaScript syntax parsing.")
    args = parser.parse_args()

    root = skill_root()
    errors = []
    resume_json = args.resume_json
    if os.path.isabs(resume_json):
        resume_json_abs = resume_json
        resume_json = os.path.relpath(resume_json_abs, root)
    add(True, errors, os.path.isfile(os.path.join(root, resume_json)), f"resume JSON not found: {args.resume_json}")

    code, stdout, stderr = run([sys.executable, "-m", "py_compile", "scripts/generate_resume.py", "scripts/build_preview.py"], root)
    add(True, errors, code == 0, "Python compile failed: " + (stdout or stderr))

    if os.path.isfile(os.path.join(root, resume_json)):
        validate_resume_json(root, resume_json, errors)
        verify_json_content(root, resume_json, errors)
    require_project_strings = os.path.isfile(os.path.join(root, resume_json)) and has_project_narrative(root, resume_json)
    verify_reference_files(root, errors)
    verify_static_files(root, args.base_name, args.output_dir, errors, require_project_strings=require_project_strings)
    verify_no_legacy_artifacts(root, errors)
    if not args.skip_node:
        verify_inline_scripts(root, args.output_dir, args.base_name, errors)

    if errors:
        print(json.dumps({"valid": False, "errors": errors}, ensure_ascii=False, indent=2))
        return 1
    print(json.dumps({"valid": True, "checked": {
        "resume_json": resume_json,
        "base_name": args.base_name,
        "output_dir": args.output_dir,
    }}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

