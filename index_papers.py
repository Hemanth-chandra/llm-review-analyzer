import re
from pathlib import Path
import chromadb
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

# PART 1: load PDFs
all_pages = []

for pdf in sorted(Path("papers").glob("*.pdf")):
    pages = PyPDFLoader(str(pdf)).load()

    for p in pages:
        p.metadata["paper"] = pdf.stem

    all_pages.extend(pages)

print("Pages before cleaning:", len(all_pages))


# PART 2: remove References sections
def drop_references(pages):
    kept, cut = [], set()

    for p in pages:
        paper = p.metadata["paper"]

        if paper in cut:
            continue

        m = re.search(
            r"\n\s*(References|REFERENCES)\s*\n",
            "\n" + p.page_content + "\n"
        )

        if m:
            text = ("\n" + p.page_content)[:m.start()].strip()

            if text:
                kept.append(
                    Document(page_content=text, metadata=p.metadata)
                )

            cut.add(paper)

        else:
            kept.append(p)

    return kept


clean_pages = drop_references(all_pages)

print("Pages after cleaning:", len(clean_pages))
from collections import Counter
before = Counter(p.metadata["paper"] for p in all_pages)
after = Counter(p.metadata["paper"] for p in clean_pages)
for paper in sorted(before):
    print(f"{paper:10} {before[paper]:3} -> {after[paper]:3} pages")

# PART 3: split into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=120
)

chunks = splitter.split_documents(clean_pages)

print("Chunks:", len(chunks))


# PART 4: store in Chroma on disk
client = chromadb.PersistentClient(path="chroma_db")

col = client.get_or_create_collection(
    "papers",
    metadata={"hnsw:space": "cosine"}
)

if col.count() == 0:
    ids, texts, metas = [], [], []

    for i, c in enumerate(chunks):
        paper = c.metadata["paper"]
        page = c.metadata["page"]

        ids.append(f"{paper}-p{page}-{i}")
        texts.append(c.page_content)
        metas.append({
            "paper": paper,
            "page": page
        })

    col.add(
        ids=ids,
        documents=texts,
        metadatas=metas
    )

print("Chunks in store:", col.count())