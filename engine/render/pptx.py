import io
import re
from typing import Dict, Set

from pptx import Presentation
from pptx.dml.color import RGBColor


TAG_RE = re.compile(r"\{\{([^}]+)\}\}")


def extract_tags(template_path: str) -> Set[str]:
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


def replace_tags(prs: Presentation, mapping: Dict[str, str]):
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for p in shape.text_frame.paragraphs:
                for run in p.runs:
                    t = run.text
                    if "{{" not in t:
                        continue
                    for k, v in mapping.items():
                        if f"{{{{{k}}}}}" not in run.text:
                            continue
                        if k.endswith(".url") and str(v).startswith("http"):
                            run.text = "Voir le post"
                            run.hyperlink.address = str(v)
                        else:
                            run.text = run.text.replace(f"{{{{{k}}}}}", str(v))
                        if run.text.strip() != t.strip():
                            if t.strip() == f"{{{{{k}}}}}":
                                shape.text_frame.word_wrap = False
                        if k.endswith("_badge"):
                            text = str(v)
                            if "▲" in text:
                                run.font.color.rgb = RGBColor(0, 128, 0)
                            elif "▼" in text:
                                run.font.color.rgb = RGBColor(200, 0, 0)
                            else:
                                run.font.color.rgb = RGBColor(80, 80, 80)


def _iter_shapes(shapes, offset_left=0, offset_top=0):
    for shape in shapes:
        if shape.shape_type == 6:  # GROUP
            yield from _iter_shapes(
                shape.shapes, offset_left + shape.left, offset_top + shape.top
            )
        else:
            yield shape, offset_left, offset_top


def replace_named_image(prs: Presentation, shape_name: str, image_bytes: bytes) -> bool:
    for slide in prs.slides:
        for shape, off_left, off_top in list(_iter_shapes(slide.shapes)):
            if shape.name != shape_name:
                continue
            left = off_left + shape.left
            top = off_top + shape.top
            width, height = shape.width, shape.height
            el = shape._element
            el.getparent().remove(el)
            slide.shapes.add_picture(
                io.BytesIO(image_bytes), left, top, width=width, height=height
            )
            return True
    return False


def _iter_all_shapes(prs):
    for slide in prs.slides:
        for shape, _, _ in list(_iter_shapes(slide.shapes)):
            yield shape


def _set_progress_bars(prs: Presentation, mapping: Dict[str, str]):
    for shape in _iter_all_shapes(prs):
        if not shape.name.startswith("lnh."):
            continue
        if not shape.has_text_frame:
            continue
        text = shape.text.strip()
        if text == "—":
            shape.width = 0
            continue
        if not text.endswith("%"):
            continue
        try:
            pct = float(text.replace("%", "").strip())
        except Exception:
            continue
        pct = max(0.0, min(100.0, pct))
        width = int(shape.width * (pct / 100.0))
        shape.width = width


def generate_pptx(template_path: str, mapping: Dict[str, str], images: Dict[str, bytes]) -> bytes:
    prs = Presentation(template_path)
    replace_tags(prs, mapping)
    _set_progress_bars(prs, mapping)
    for shape_name, img_bytes in images.items():
        if img_bytes:
            replace_named_image(prs, shape_name, img_bytes)
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.read()
