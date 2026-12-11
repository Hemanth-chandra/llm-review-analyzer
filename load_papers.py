from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# STEP 1: load every PDF in the papers folder
all_pages = []
for pdf in sorted(Path("papers").glob("*.pdf")):
    pages = PyPDFLoader(str(pdf)).load()
    for p in pages:
        p.metadata["paper"] = pdf.stem
    print(f"{pdf.stem:10} {len(pages)} pages")
    all_pages.extend(pages)

print("Total pages:", len(all_pages))

# STEP 2: split pages into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=120
)
chunks = splitter.split_documents(all_pages)
print("Total chunks:", len(chunks))

# STEP 3: look at one chunk
sample = chunks[50]
print("\nSAMPLE METADATA:", sample.metadata["paper"], "page", sample.metadata["page"] + 1)
print(sample.page_content)

# STEP 4: chunk size experiment
print("\n--- CHUNK SIZE EXPERIMENT ---")

for size in [300, 800, 1500]:
    sp = RecursiveCharacterTextSplitter(
        chunk_size=size,
        chunk_overlap=int(size * 0.15)
    )
    ch = sp.split_documents(all_pages)
    refs = sum("Proceedings" in c.page_content for c in ch)

    print(f"size {size:5}: {len(ch):4} chunks | {refs} look like references")