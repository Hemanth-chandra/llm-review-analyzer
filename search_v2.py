import csv
import chromadb

# STEP 1: Read reviews.csv
with open("reviews.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

print("Reviews loaded:", len(rows))

# STEP 2: Create Chroma client and collection
client = chromadb.Client()

col = client.get_or_create_collection(
    "reviews",
    metadata={"hnsw:space": "cosine"}
)

# STEP 3: Prepare 3 lists
ids = []
texts = []
metas = []

for i, row in enumerate(rows):
    ids.append(f"r{i}")
    texts.append(row["review"])
    metas.append({
        "my_label": row["my_label"].strip().capitalize()
    })

# STEP 4: Add data to Chroma
col.add(
    ids=ids,
    documents=texts,
    metadatas=metas
)

print("Stored in Chroma:", col.count())

# STEP 5: Get search query from user
query = input("Search: ")

# STEP 6: Search top 3 results
res = col.query(
    query_texts=[query],
    n_results=3
)

# STEP 7: Print results
for doc, dist, meta in zip(
    res["documents"][0],
    res["distances"][0],
    res["metadatas"][0]
):
    print(f"{round(dist, 3)} | {meta['my_label']:8} | {doc}")