import fitz
import docx

def parse_txt(file_path: str) -> str:
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(file_path, "r", encoding="gbk") as f:
            return f.read()
def parse_pdf(file_path: str) -> str:
    text= ""
    doc=fitz.open(file_path)
    for page in doc:
        text += page.get_text()
    doc.close()
    return text.strip()
def parse_docx(file_path: str) -> str:
    document = docx.Document(file_path)
    paragraphs = []
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            paragraphs.append(paragraph.text.strip())
    return "\n".join(paragraphs)
def parse_resume(file_path: str) -> str:
    lower_path = file_path.lower()
    if lower_path.endswith(".pdf"):
        return parse_pdf(file_path)
    if lower_path.endswith(".docx"):
        return parse_docx(file_path)
    if lower_path.endswith(".txt"):
        return parse_txt(file_path)
    raise ValueError("不支持该文件格式，只支持.txt,.docs,.pdf")