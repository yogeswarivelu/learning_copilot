from pypdf import PdfReader
import os
import json


def load_pdf(file_path, source_name):
    reader = PdfReader(file_path)
    documents = []

    for page_num, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and text.strip():
            documents.append({
                "text": text.strip(),
                "metadata": {
                    "source": source_name,
                    "page": page_num + 1
                }
            })
    return documents


def load_pdfs_from_folder(folder_path, source_prefix):
    all_documents = []

    for filename in os.listdir(folder_path):
        if filename.lower().endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)

            # Create clean source name
            name = filename.replace(".pdf", "").replace("_", " ").title()
            source_name = f"{source_prefix}: {name}"

            print(f"Loading {source_name}")

            docs = load_pdf(file_path, source_name)
            all_documents.extend(docs)

    return all_documents

def save_to_json(data, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def load_from_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

if __name__ == "__main__":
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    slides_path = os.path.join(BASE_DIR, "data", "slides")
    syllabus_path = os.path.join(BASE_DIR, "data", "syllabus")
    exams_path = os.path.join(BASE_DIR, "data", "exams")
    processed_path = os.path.join(BASE_DIR, "data", "processed")

    os.makedirs(processed_path, exist_ok=True)

    all_docs = []

    all_docs.extend(load_pdfs_from_folder(slides_path, "Slides"))
    all_docs.extend(load_pdfs_from_folder(syllabus_path, "Syllabus"))
    all_docs.extend(load_pdfs_from_folder(exams_path, "Exam"))

    output_file = os.path.join(processed_path, "data_structures_docs.json")
    save_to_json(all_docs, output_file)

    print(f"\nSaved {len(all_docs)} pages to:")
    print(output_file)

    print("\nSample document:")
    print(all_docs[0])
