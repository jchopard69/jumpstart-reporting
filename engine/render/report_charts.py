import io
from typing import Dict

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


def extract_chart_images(report_pptx_bytes: bytes, template_path: str) -> Dict[str, bytes]:
    report = Presentation(io.BytesIO(report_pptx_bytes))
    template = Presentation(template_path)

    image_map: Dict[str, bytes] = {}
    slide_count = min(len(report.slides), len(template.slides))

    for idx in range(slide_count):
        rep_slide = report.slides[idx]
        tmpl_slide = template.slides[idx]

        placeholders = [
            s for s in tmpl_slide.shapes if s.name and s.name.startswith("CHART_")
        ]
        if not placeholders:
            continue
        placeholders = sorted(placeholders, key=lambda s: s.left)

        pics = [s for s in rep_slide.shapes if s.shape_type == MSO_SHAPE_TYPE.PICTURE]
        if not pics:
            continue
        pics = sorted(pics, key=lambda s: s.left)

        for ph, pic in zip(placeholders, pics):
            try:
                image_map[ph.name] = pic.image.blob
            except Exception:
                continue

    return image_map
