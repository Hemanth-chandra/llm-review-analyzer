import csv
import chromadb

# STEP 1: read reviews.csv
with open("reviews.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

print("Reviews loaded:", len(rows))

# STEP 2: create Chroma and collection
client = chromadb.Client()
col = client.get_or_create_collection(
    "reviews",
    metadata={"hnsw:space": "cosine"}
)

# STEP 3: prepare lists
ids = []
texts = []
metas = []

for i, row in enumerate(rows):
    ids.append(f"r{i}")
    texts.append(row["review"])
    metas.append({"my_label": row["my_label"].strip().capitalize()})

# STEP 4: add data to Chroma
col.add(
    ids=ids,
    documents=texts,
    metadatas=metas
)

print("Stored in Chroma:", col.count())

# STEP 5: search by meaning
queries = ["late delivery", "bad customer support", "cheap prices"]

for q in queries:
    res = col.query(query_texts=[q], n_results=3)

    print("\nQUERY:", q)

    for doc, dist, meta in zip(
        res["documents"][0],
        res["distances"][0],
        res["metadatas"][0]
    ):
        print(f"  {round(dist, 3)} | {meta['my_label']:8} | {doc}")

# STEP 6: Positive reviews only
res = col.query(
    query_texts=["late delivery"],
    n_results=2,
    where={"my_label": "Positive"}
)

print("\nPOSITIVE ONLY:", res["documents"][0])