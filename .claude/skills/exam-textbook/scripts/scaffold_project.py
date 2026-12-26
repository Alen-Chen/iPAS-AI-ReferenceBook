#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scaffold_project.py — Create a new exam-textbook project from a config file.

Reads ``exam-textbook.config.yaml`` (see references/01-intake-and-config.md),
renders content templates, copies the parameterised ``assets/pipeline-template``
to ``<target>/book_project/``, and writes a generated ``book_project/config.yaml``
plus root ``README.md``, ``.gitignore`` and ``memory-bank/`` skeletons.

Linux only. Refuses to write into a non-empty target unless ``--force`` is given.
``--dry-run`` prints the planned actions without writing anything.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
CONTENT_TEMPLATES = SKILL_DIR / "assets" / "content-templates"
PIPELINE_TEMPLATE = SKILL_DIR / "assets" / "pipeline-template"

CN_NUMERALS = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
               "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八",
               "十九", "二十", "二十一", "二十二", "二十三", "二十四", "二十五",
               "二十六", "二十七", "二十八", "二十九", "三十"]
LANGUAGES = ("zh-Hant", "zh-Hans", "en")

LANGUAGE_PRESETS = {
    "zh-Hant": {
        "chapter_template": "chapter.zh-Hant.md",
        "level_labels": {"junior": "初級", "intermediate": "中級"},
        "outline_file": "{subject_id}_{subject_title}_課程大綱.md",
        "toc_file": "{subject_id}_{subject_title}_參考書目錄.md",
        "appendix_file": "{subject_id}_附錄_課後練習參考答案.md",
        "chapter_file": "{subject_id}_參考書_第{cn}章_{title}.md",
        "chapter_glob": "{subject_id}_參考書_第*章_*.md",
        "appendix_glob": "{subject_id}_附錄_*.md",
        "chapter_stub_title": "待命名",
        "markers": {"extended": "<mark>延伸</mark>", "supplement": "<mark>補充</mark>"},
        "fonts": {
            "body": ["Noto Sans CJK TC", "Noto Sans"],
            "heading": ["Noto Sans CJK TC", "Noto Sans"],
            "code": ["JetBrainsMono NF", "Noto Sans Mono CJK TC", "Noto Sans Mono"],
            "quote": ["Noto Serif CJK TC", "Noto Serif"],
        },
        "license_line": "本著作採創用 CC 姓名標示－非商業性－相同方式分享 4.0 授權釋出（CC BY-NC-SA 4.0）。",
        "license_name": "CC BY-NC-SA 4.0",
        "lang_metadata": "zh-Hant",
    },
    "zh-Hans": {
        "chapter_template": "chapter.zh-Hans.md",
        "level_labels": {"junior": "初级", "intermediate": "中级"},
        "outline_file": "{subject_id}_{subject_title}_课程大纲.md",
        "toc_file": "{subject_id}_{subject_title}_参考书目录.md",
        "appendix_file": "{subject_id}_附录_课后练习参考答案.md",
        "chapter_file": "{subject_id}_参考书_第{cn}章_{title}.md",
        "chapter_glob": "{subject_id}_参考书_第*章_*.md",
        "appendix_glob": "{subject_id}_附录_*.md",
        "chapter_stub_title": "待命名",
        "markers": {"extended": "<mark>延伸</mark>", "supplement": "<mark>补充</mark>"},
        "fonts": {
            "body": ["Noto Sans CJK SC", "Noto Sans"],
            "heading": ["Noto Sans CJK SC", "Noto Sans"],
            "code": ["JetBrainsMono NF", "Noto Sans Mono CJK SC", "Noto Sans Mono"],
            "quote": ["Noto Serif CJK SC", "Noto Serif"],
        },
        "license_line": "本著作采用知识共享 署名-非商业性使用-相同方式分享 4.0 授权发布（CC BY-NC-SA 4.0）。",
        "license_name": "CC BY-NC-SA 4.0",
        "lang_metadata": "zh-Hans",
    },
    "en": {
        "chapter_template": "chapter.en.md",
        "level_labels": {"junior": "Junior", "intermediate": "Intermediate"},
        "outline_file": "{subject_id}_course-outline.md",
        "toc_file": "{subject_id}_reference-toc.md",
        "appendix_file": "{subject_id}_appendix-answers.md",
        "chapter_file": "{subject_id}_chapter-{num:02d}_{slug}.md",
        "chapter_glob": "{subject_id}_chapter-*.md",
        "appendix_glob": "{subject_id}_appendix-*.md",
        "chapter_stub_title": "Untitled",
        "markers": {"extended": "<mark>Extended</mark>", "supplement": "<mark>Supplementary</mark>"},
        "fonts": {
            "body": ["Noto Sans", "DejaVu Sans"],
            "heading": ["Noto Sans", "DejaVu Sans"],
            "code": ["JetBrains Mono", "JetBrainsMono NF", "Noto Sans Mono", "DejaVu Sans Mono"],
            "quote": ["Noto Serif", "DejaVu Serif"],
        },
        "license_line": "This work is released under CC BY-NC-SA 4.0.",
        "license_name": "CC BY-NC-SA 4.0",
        "lang_metadata": "en",
    },
}


@dataclass
class SubjectConfig:
    subject_id: str
    slug: str
    title: str
    level: str = "junior"
    chapters: int = 16
    hours_per_week: int = 2
    guide_available: bool = False
    guide_section_map: str = ""
    errata_available: bool = False
    errata_version: str = ""
    past_exam_sets: list = field(default_factory=list)


@dataclass
class ExamTextbookConfig:
    exam_id: str
    exam_title: str
    language: str = "zh-Hant"
    author: str = "Author"
    license: str = "CC-BY-NC-SA-4.0"
    authority: str = ""
    disclaimer: str = ""
    subjects: list = field(default_factory=list)

    def validate(self) -> list[str]:
        errors = []
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", self.exam_id or ""):
            errors.append("exam_id must be a lowercase ASCII slug")
        if self.language not in LANGUAGES:
            errors.append(f"language must be one of {LANGUAGES}")
        if not self.subjects:
            errors.append("at least one subject is required")
        ids = [s.subject_id for s in self.subjects]
        if len(ids) != len(set(ids)):
            errors.append("subject_id values must be unique")
        for s in self.subjects:
            if not (1 <= s.chapters <= len(CN_NUMERALS)):
                errors.append(f"{s.subject_id}: chapters must be 1..{len(CN_NUMERALS)}")
            if s.hours_per_week < 1:
                errors.append(f"{s.subject_id}: hours_per_week must be >= 1")
            if s.guide_available and not s.guide_section_map:
                errors.append(f"{s.subject_id}: guide.section_map required when guide is available")
        return errors

    def to_dict(self) -> dict:
        return {
            "exam_id": self.exam_id, "exam_title": self.exam_title,
            "language": self.language, "author": self.author,
            "license": self.license, "authority": self.authority,
            "disclaimer": self.disclaimer,
            "subjects": [
                {"subject_id": s.subject_id, "slug": s.slug, "title": s.title,
                 "level": s.level, "chapters": s.chapters,
                 "hours_per_week": s.hours_per_week,
                 "guide": {"available": s.guide_available, "section_map": s.guide_section_map},
                 "errata": {"available": s.errata_available, "version": s.errata_version},
                 "past_exam_sets": s.past_exam_sets}
                for s in self.subjects],
        }


def chapter_number_cn(n: int) -> str:
    if not 1 <= n <= len(CN_NUMERALS):
        raise ValueError(f"chapter number out of range: {n}")
    return CN_NUMERALS[n - 1]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "chapter"


def load_config(path: Path) -> ExamTextbookConfig:
    with open(path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    subjects = []
    for s in raw.get("subjects", []) or []:
        guide, errata = s.get("guide") or {}, s.get("errata") or {}
        subjects.append(SubjectConfig(
            subject_id=s.get("subject_id", ""), slug=s.get("slug", s.get("title", "")),
            title=s.get("title", ""), level=s.get("level", "junior"),
            chapters=int(s.get("chapters", 16)), hours_per_week=int(s.get("hours_per_week", 2)),
            guide_available=bool(guide.get("available", False)),
            guide_section_map=guide.get("section_map", "") or "",
            errata_available=bool(errata.get("available", False)),
            errata_version=errata.get("version", "") or "",
            past_exam_sets=list(s.get("past_exam_sets", []) or [])))
    return ExamTextbookConfig(
        exam_id=raw.get("exam_id", ""), exam_title=raw.get("exam_title", ""),
        language=raw.get("language", "zh-Hant"), author=raw.get("author", "Author"),
        license=raw.get("license", "CC-BY-NC-SA-4.0"),
        authority=raw.get("authority", "") or "", disclaimer=raw.get("disclaimer", "") or "",
        subjects=subjects)


def render_template(text: str, ctx: dict) -> str:
    rendered = text
    for key, value in ctx.items():
        rendered = rendered.replace("${" + key + "}", str(value))
    leftover = re.findall(r"\$\{[^}]+\}", rendered)
    if leftover:
        raise ValueError(f"unresolved placeholders: {sorted(set(leftover))}")
    return rendered



def generate_pipeline_config(cfg: ExamTextbookConfig) -> dict:
    preset = LANGUAGE_PRESETS[cfg.language]
    books = {}
    for s in cfg.subjects:
        level_label = preset["level_labels"].get(s.level, s.level)
        outline_name = preset["outline_file"].format(subject_id=s.subject_id, subject_title=s.title)
        toc_name = preset["toc_file"].format(subject_id=s.subject_id, subject_title=s.title)
        if cfg.language == "en":
            subtitle = f"{cfg.exam_title} ({level_label}) — {s.title}"
        else:
            subtitle = f"{cfg.exam_title}（{level_label}）{s.title} 參考書"
        books[s.subject_id] = {
            "subject_id": s.subject_id,
            "source_dir": f"../{s.slug}",
            "title": s.title,
            "subtitle": subtitle,
            "short_title": f"{cfg.exam_title} {s.title}",
            "chapter_glob": preset["chapter_glob"].format(subject_id=s.subject_id),
            "appendix_glob": preset["appendix_glob"].format(subject_id=s.subject_id),
            "expected_chapters": s.chapters,
            "hours_per_week": s.hours_per_week,
            "language": cfg.language,
            "front_matter_sources": ["../README.md", toc_name, outline_name],
        }
    return {
        "version": "1.0.0",
        "author": cfg.author,
        "copyright_year": str(date.today().year),
        "language": cfg.language,
        "exam_title": cfg.exam_title,
        "license_line": preset["license_line"],
        "disclaimer": cfg.disclaimer or "",
        "books": books,
        "page": {"trim_width_mm": 148, "trim_height_mm": 210, "bleed_mm": 3,
                 "margin_top_mm": 15, "margin_bottom_mm": 18,
                 "margin_inside_mm": 18, "margin_outside_mm": 14},
        "font_sizes": {"chapter_title": 24, "h1": 17, "h2": 13, "h3": 12, "body": 10.5,
                       "table": 9.5, "caption": 9, "header": 8, "page_number": 8,
                       "note": 9, "code_block": 8.5, "code_inline": 9},
        "fonts": preset["fonts"],
        "colors": {"chapter_accent": "#1F3A5F", "body": "#000000", "secondary": "#404040",
                   "info_bg": "#F2F2F2", "exam_accent": "#1F4E79"},
        "paragraph": {"leading": 1.55, "justify": True},
        "toc": {"depth": 2, "title": "目錄" if cfg.language != "en" else "Contents"},
        "binding": {"page_count_multiple": 4},
    }


def _weekly_sections(cfg, subject: SubjectConfig, preset) -> str:
    if cfg.language == "en":
        return "\n\n".join(
            f"### Week {n}: TODO: Week title\n**Corresponding chapter: TODO**\n\n"
            f"- TODO: Learning content.\n- [Teaching plan] Lecture 1 hour; practice 1 hour."
            for n in range(1, subject.chapters + 1))
    return "\n\n".join(
        f"### 第 {n} 週：TODO：本週標題\n**對應章節：TODO**\n\n"
        f"- TODO：本週學習內容。\n- 【教學安排】講授 1 小時；演練 1 小時。"
        for n in range(1, subject.chapters + 1))


def _toc_sections(cfg, subject: SubjectConfig) -> str:
    parts = []
    for n in range(1, subject.chapters + 1):
        if cfg.language == "en":
            parts.append(f"### Chapter {n} TODO: Chapter title\n{n}.1 TODO: First section")
        else:
            parts.append(f"### 第{chapter_number_cn(n)}章 TODO：章節標題\n{n}.1 TODO：第一節標題")
    return "\n\n".join(parts)


def _appendix_sections(cfg, subject: SubjectConfig) -> str:
    parts = []
    for n in range(1, subject.chapters + 1):
        if cfg.language == "en":
            parts.append(f"## Chapter {n} TODO: Chapter title\n\n### Homework answers\n\nTODO: answers and explanations.")
        else:
            parts.append(f"## 第{chapter_number_cn(n)}章 TODO：章節標題\n\n### 課後練習答案\n\nTODO：答案與解析。")
    return "\n\n".join(parts)


GITIGNORE = """# Official files (publisher copyright — never publish with this book)
official_references/*.pdf
official_references/**/*.pdf
official_references/README.md

# Build output
*.pdf
*.epub
*.html
book/
_export/

# Generated Typst intermediates (rebuildable from Markdown)
book_project/subjects/*/chapters/
book_project/subjects/*/book_print.typ
book_project/subjects/*/book_preview.typ
book_project/subjects/*/reports/
book_project/subjects/*/assets/
book_project/preview_renders/

# Toolchain
book_project/tools/mermaid/node_modules/
__pycache__/
*.pyc
.venv/

# Editors / OS
.vscode/
.obsidian/
.DS_Store
Thumbs.db
*.swp
*~

# Working documents
implementation_plan.md
*.zip
*.tar.gz
"""



def _write(path: Path, text: str, actions: list, dry_run: bool) -> None:
    actions.append(str(path))
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def init_project(root: Path, cfg: ExamTextbookConfig, force: bool = False,
                 dry_run: bool = False) -> list[str]:
    if root.exists() and any(root.iterdir()) and not force:
        raise SystemExit(f"target is not empty: {root} (use --force to overwrite)")
    if not PIPELINE_TEMPLATE.is_dir():
        raise SystemExit(f"pipeline template missing: {PIPELINE_TEMPLATE}")
    preset = LANGUAGE_PRESETS[cfg.language]
    today = date.today().isoformat()
    actions: list[str] = []
    if not dry_run:
        root.mkdir(parents=True, exist_ok=True)
    _write(root / "exam-textbook.config.yaml",
           yaml.safe_dump(cfg.to_dict(), allow_unicode=True, sort_keys=False), actions, dry_run)

    for subject in cfg.subjects:
        subject_dir = root / subject.slug
        base_ctx = {
            "exam_title": cfg.exam_title, "exam_id": cfg.exam_id,
            "author": cfg.author, "language": cfg.language,
            "subject_id": subject.subject_id, "subject_title": subject.title,
            "subject_slug": subject.slug,
            "subject_level_label": preset["level_labels"].get(subject.level, subject.level),
            "chapters": subject.chapters, "hours_per_week": subject.hours_per_week,
            "total_hours": subject.chapters * subject.hours_per_week,
            "credits": max(1, subject.chapters * subject.hours_per_week // 16),
            "midterm_week": max(1, subject.chapters // 2),
            "extended_marker": preset["markers"]["extended"],
            "supplement_marker": preset["markers"]["supplement"],
            "copyright_year": today[:4],
        }
        outline_name = preset["outline_file"].format(subject_id=subject.subject_id, subject_title=subject.title)
        _write(subject_dir / outline_name,
               render_template((CONTENT_TEMPLATES / "course-outline.md").read_text(encoding="utf-8"),
                               {**base_ctx, "weekly_sections": _weekly_sections(cfg, subject, preset),
                                "errata_ref": (f"- 官方《{cfg.exam_title}學習指引勘誤表》（{subject.errata_version}）。"
                                               if subject.errata_available else "")}),
               actions, dry_run)
        toc_name = preset["toc_file"].format(subject_id=subject.subject_id, subject_title=subject.title)
        _write(subject_dir / toc_name,
               render_template((CONTENT_TEMPLATES / "reference-toc.md").read_text(encoding="utf-8"),
                               {**base_ctx, "toc_sections": _toc_sections(cfg, subject)}),
               actions, dry_run)
        appendix_name = preset["appendix_file"].format(subject_id=subject.subject_id, subject_title=subject.title)
        _write(subject_dir / appendix_name,
               render_template((CONTENT_TEMPLATES / "appendix-answers.md").read_text(encoding="utf-8"),
                               {**base_ctx, "appendix_sections": _appendix_sections(cfg, subject)}),
               actions, dry_run)
        chapter_tpl = (CONTENT_TEMPLATES / preset["chapter_template"]).read_text(encoding="utf-8")
        for n in range(1, subject.chapters + 1):
            if cfg.language == "en":
                fname = preset["chapter_file"].format(
                    subject_id=subject.subject_id, num=n, slug=slugify(preset["chapter_stub_title"]))
            else:
                fname = preset["chapter_file"].format(
                    subject_id=subject.subject_id, cn=chapter_number_cn(n),
                    title=preset["chapter_stub_title"])
            _write(subject_dir / fname,
                   render_template(chapter_tpl, {**base_ctx,
                           "chapter_number": n, "chapter_number_cn": chapter_number_cn(n),
                           "chapter_title": preset["chapter_stub_title"], "week": n,
                           "guide_section": subject.guide_section_map or "TODO",
                           "errata_note": (f" 已納入官方勘誤表（{subject.errata_version}）更正後之敘述。"
                                          if subject.errata_available else "")}),
                   actions, dry_run)
    subject_list = "\n".join(
        f"- **{preset['level_labels'].get(s.level, s.level)} {s.subject_id}：{s.title}**"
        f" —— {s.chapters} 章、每週 {s.hours_per_week} 小時"
        if cfg.language != "en" else
        f"- **{preset['level_labels'].get(s.level, s.level)} {s.subject_id}: {s.title}**"
        f" — {s.chapters} chapters, {s.hours_per_week} h/week"
        for s in cfg.subjects)
    navigation = "\n".join(
        f"- {s.title}：[{preset['outline_file'].format(subject_id=s.subject_id, subject_title=s.title)}]"
        f"({s.slug}/{preset['outline_file'].format(subject_id=s.subject_id, subject_title=s.title)})"
        for s in cfg.subjects)
    _write(root / "README.md",
           render_template((CONTENT_TEMPLATES / "root-README.md").read_text(encoding="utf-8"),
                           {"exam_title": cfg.exam_title, "exam_id": cfg.exam_id,
                            "author": cfg.author, "copyright_year": today[:4],
                            "license_name": preset["license_name"],
                            "extended_marker": preset["markers"]["extended"],
                            "subject_count": len(cfg.subjects),
                            "chapters": cfg.subjects[0].chapters if cfg.subjects else 16,
                            "hours_per_week": cfg.subjects[0].hours_per_week if cfg.subjects else 2,
                            "total_hours": (cfg.subjects[0].chapters * cfg.subjects[0].hours_per_week
                                            if cfg.subjects else 32),
                            "subject_list": subject_list, "navigation": navigation}),
           actions, dry_run)
    _write(root / ".gitignore", GITIGNORE, actions, dry_run)
    _write(root / "LICENSE",
           f"Copyright (c) {today[:4]} {cfg.author}. All rights reserved.\n\n"
           f"This work is released under {cfg.license}.\n"
           "Full licence text: https://creativecommons.org/licenses/by-nc-sa/4.0/\n",
           actions, dry_run)
    for name in ("projectbrief.md", "progress.md"):
        _write(root / "memory-bank" / name,
               render_template((CONTENT_TEMPLATES / "memory-bank" / name).read_text(encoding="utf-8"),
                               {"exam_title": cfg.exam_title, "author": cfg.author,
                                "copyright_year": today[:4], "today": today,
                                "subject_count": len(cfg.subjects),
                                "total_chapters": sum(s.chapters for s in cfg.subjects),
                                "chapters": cfg.subjects[0].chapters if cfg.subjects else 16,
                                "hours_per_week": cfg.subjects[0].hours_per_week if cfg.subjects else 2,
                                "total_hours": (cfg.subjects[0].chapters * cfg.subjects[0].hours_per_week
                                                if cfg.subjects else 32),
                                "subject_list": subject_list}),
               actions, dry_run)
    actions.append(str(root / "book_project/ (from assets/pipeline-template/)"))
    if not dry_run:
        shutil.copytree(PIPELINE_TEMPLATE, root / "book_project",
                        ignore=shutil.ignore_patterns("__pycache__", "node_modules", "subjects"),
                        dirs_exist_ok=True)
        with open(root / "book_project" / "config.yaml", "w", encoding="utf-8") as f:
            yaml.safe_dump(generate_pipeline_config(cfg), f, allow_unicode=True, sort_keys=False)

    return actions



def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Scaffold a new exam-textbook project")
    ap.add_argument("--config", required=True, help="Path to exam-textbook.config.yaml")
    ap.add_argument("--target", default=".", help="Project root (default: current directory)")
    ap.add_argument("--force", action="store_true", help="Allow writing into a non-empty target")
    ap.add_argument("--dry-run", action="store_true", help="Print planned actions only")
    args = ap.parse_args(argv)

    config_path = Path(args.config)
    if not config_path.is_file():
        print(f"config not found: {config_path}", file=sys.stderr)
        return 1
    try:
        cfg = load_config(config_path)
        errors = cfg.validate()
        if errors:
            for e in errors:
                print(f"config error: {e}", file=sys.stderr)
            return 1
        actions = init_project(Path(args.target).resolve(), cfg,
                               force=args.force, dry_run=args.dry_run)
    except (ValueError, OSError, yaml.YAMLError) as exc:
        print(f"scaffold failed: {exc}", file=sys.stderr)
        return 1
    verb = "Would create" if args.dry_run else "Created"
    print(f"[scaffold] {verb} {len(actions)} items:")
    for a in actions:
        print(f"  - {a}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

