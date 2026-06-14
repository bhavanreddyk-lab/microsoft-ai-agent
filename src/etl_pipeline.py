import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import uuid

print("🔌 Connecting to Qdrant...")
client = QdrantClient(url="http://localhost:6333")

# Delete old collection if exists and create fresh one
collections = client.get_collections().collections
collection_names = [c.name for c in collections]
if "reports" in collection_names:
    client.delete_collection("reports")
    print("🗑️ Deleted old collection")

client.create_collection(
    collection_name="reports",
    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
)
print("✅ Created fresh Qdrant collection")

# Load embedding model
print("⏳ Loading embedding model (first time takes 1-2 minutes)...")
embeddings_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
print("✅ Embedding model loaded!")

# Process PDFs
documents_folder = "documents"
pdf_files = [f for f in os.listdir(documents_folder) if f.endswith(".pdf")]
print(f"\n📂 Found {len(pdf_files)} PDF files: {pdf_files}")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

points = []
for pdf_file in pdf_files:
    print(f"\n📄 Processing: {pdf_file}")

    # Get company and year from filename
    parts = pdf_file.replace(".pdf", "").split("_")
    company = parts[0].capitalize()
    year = parts[1] if len(parts) > 1 else "unknown"

    try:
        loader = PyPDFLoader(os.path.join(documents_folder, pdf_file))
        pages = loader.load()
        chunks = splitter.split_documents(pages)
        print(f"   → {len(pages)} pages, {len(chunks)} chunks")

        for chunk in chunks:
            # Clean the text
            text = chunk.page_content.strip()
            if len(text) < 50:  # Skip very short chunks
                continue

            vector = embeddings_model.embed_query(text)
            points.append(PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "text": text,
                    "company_name": company,
                    "document_year": year,
                    "source": pdf_file
                }
            ))
    except Exception as e:
        print(f"   ❌ Error processing {pdf_file}: {e}")
        continue

# Upload in batches
print(f"\n⏳ Uploading {len(points)} chunks to Qdrant...")
batch_size = 100
for i in range(0, len(points), batch_size):
    batch = points[i:i+batch_size]
    client.upsert(collection_name="reports", points=batch)
    print(f"   Uploaded {min(i+batch_size, len(points))}/{len(points)} chunks")

print(f"\n✅ Successfully stored {len(points)} chunks in Qdrant!")
print("🎉 ETL Pipeline complete!")