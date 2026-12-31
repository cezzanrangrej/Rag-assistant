import re
import pymupdf
from pathlib import Path
from langchain_core.documents import Document
from langchain_community.document_loaders import TextLoader
from rapidocr_onnxruntime import RapidOCR
from config import DATA_DIR

engine = RapidOCR()
IMAGES = (".png", ".jpg", ".jpeg")

def list_files():
    return [p for p in Path(DATA_DIR).rglob("*")
            if p.suffix.lower() in (".pdf", ".txt", ".md") + IMAGES]

def ocr(image):
    result, _ = engine(image)
    rows = []  # keep words on the same line together (helps tables)
    for box, text, _ in sorted(result or [], key=lambda r: r[0][0][1]):
        x, y = box[0]
        height = box[3][1] - y
        if rows and abs(y - rows[-1][0]) < height * 0.5:
            rows[-1][1].append((x, text))
        else:
            rows.append((y, [(x, text)]))
    return "\n".join("  ".join(t for _, t in sorted(cells)) for _, cells in rows)

def needs_ocr(page, text):
    if len(text.strip()) < 50:
        return True
    covered = sum((pymupdf.Rect(i["bbox"]) & page.rect).get_area()
                  for i in page.get_image_info())
    return covered > 0.25 * page.rect.get_area()

def load_pdf(path):
    docs = []
    with pymupdf.open(path) as pdf:
        for number, page in enumerate(pdf):
            text = page.get_text()
            if needs_ocr(page, text):
                text = ocr(page.get_pixmap(dpi=200).tobytes("png")) or text
            docs.append(Document(page_content=text,
                                 metadata={"source": str(path), "page": number}))
    return docs

def load_file(path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        docs = load_pdf(path)
    elif ext in IMAGES:
        docs = [Document(page_content=ocr(path.read_bytes()),
                         metadata={"source": str(path)})]
    else:
        docs = TextLoader(str(path), autodetect_encoding=True).load()
    match = re.search(r"module[-_ ]*0*(\d+)", path.name, re.I)
    if match:
        for d in docs:
            d.metadata["module"] = int(match.group(1))
    return docs