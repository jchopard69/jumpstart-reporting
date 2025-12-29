import io
from pptx import Presentation

def replace_tags(prs: Presentation, mapping: dict):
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
                        run.text = run.text.replace(f"{{{{{k}}}}}", str(v))

def replace_named_image(prs: Presentation, shape_name: str, image_bytes: bytes) -> bool:
    for slide in prs.slides:
        for shape in list(slide.shapes):
            if shape.name != shape_name:
                continue
            left, top, width, height = shape.left, shape.top, shape.width, shape.height
            el = shape._element
            el.getparent().remove(el)
            slide.shapes.add_picture(io.BytesIO(image_bytes), left, top, width=width, height=height)
            return True
    return False

def generate_pptx(template_path: str, mapping: dict, images: dict) -> bytes:
    prs = Presentation(template_path)
    replace_tags(prs, mapping)
    for shape_name, img_bytes in images.items():
        if img_bytes:
            replace_named_image(prs, shape_name, img_bytes)
    buf = io.BytesIO()
    prs.save(buf)
    buf.seek(0)
    return buf.read()
