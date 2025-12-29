import json
import os
import re
from dataclasses import dataclass
from typing import Dict, List, Set

from pptx import Presentation

TAG_RE = re.compile(r"\{\{([^}]+)\}\}")


@dataclass
class ClientConfig:
    slug: str
    label: str
    template: str
    primary_color: str
    networks: List[str]
    top_posts: List[str]
    needs_posts_csv: bool
    next_steps_count: int
    needs_content_stats: bool
    manual_fields: List[Dict[str, str]]
    expected_tags: Set[str]
    network_metrics: Dict[str, Set[str]]
    global_metrics: Set[str]


def _extract_tags_from_template(template_path: str) -> Set[str]:
    prs = Presentation(template_path)
    tags: Set[str] = set()
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for p in shape.text_frame.paragraphs:
                for run in p.runs:
                    if not run.text:
                        continue
                    for m in TAG_RE.findall(run.text):
                        tags.add(m.strip())
    return tags


def _derive_metrics(tags: Set[str]) -> tuple[Dict[str, Set[str]], Set[str]]:
    network_metrics: Dict[str, Set[str]] = {}
    global_metrics: Set[str] = set()
    for tag in tags:
        if "." not in tag:
            continue
        scope, metric = tag.split(".", 1)
        if scope.startswith("top_") or scope.startswith("next_step_"):
            continue
        if scope == "lnh":
            continue
        if metric.startswith("evo_"):
            continue
        if scope == "global":
            global_metrics.add(metric.replace("_delta_pct", "").replace("_delta", ""))
        elif scope not in ("top", "next_step"):
            network_metrics.setdefault(scope, set()).add(metric.replace("_delta_pct", "").replace("_delta", ""))
    return network_metrics, global_metrics


def _load_config_file(path: str) -> ClientConfig:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    expected_tags = _extract_tags_from_template(raw["template"])
    network_metrics, global_metrics = _derive_metrics(expected_tags)
    return ClientConfig(
        slug=raw["slug"],
        label=raw["label"],
        template=raw["template"],
        primary_color=raw.get("primary_color", "#000000"),
        networks=raw["networks"],
        top_posts=raw.get("top_posts", []),
        needs_posts_csv=bool(raw.get("needs_posts_csv", False)),
        next_steps_count=int(raw.get("next_steps_count", 3)),
        needs_content_stats=bool(raw.get("needs_content_stats", False)),
        manual_fields=list(raw.get("manual_fields", [])),
        expected_tags=expected_tags,
        network_metrics=network_metrics,
        global_metrics=global_metrics,
    )


def list_clients(config_dir: str = "engine/clients") -> List[ClientConfig]:
    items = []
    for name in os.listdir(config_dir):
        if not name.endswith(".json"):
            continue
        items.append(_load_config_file(os.path.join(config_dir, name)))
    return sorted(items, key=lambda c: c.label.lower())


def load_client(slug: str, config_dir: str = "engine/clients") -> ClientConfig:
    path = os.path.join(config_dir, f"{slug}.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Config client introuvable: {path}")
    return _load_config_file(path)
