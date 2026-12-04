import logging
from pathlib import Path


from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session

from app.celery_app import celery_app
from app.database import SessionLocal
from app.models import Document, DocumentChunk
from app.pdf_utils import extract_text_from_pdf
from app.chunking import split_text_into_chunks
from app.redis_client import redis_client


logger = logging.getLogger(__name__)

UPLOAD_DIR = Path("uploads")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the embedding model once when the worker starts.
embedding_model = SentenceTransformer(MODEL_NAME)


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3},
)
def process_document(self, document_id: int):
    db: Session = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .with_for_update()
            .first()
        )
        if document is None:
            logger.warning("Document %s was not found", document_id)
            return {"status": "not_found", "document_id": document_id}

        file_path = UPLOAD_DIR / document.filename

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Uploaded PDF not found: {file_path}"
            )

        # Extract PDF text.
        extracted_text = extract_text_from_pdf(file_path)
        document.extracted_text = extracted_text

        # Split extracted text into chunks.
        chunks = split_text_into_chunks(extracted_text)

        if not chunks:
            document.status = "needs_ocr"
            db.commit()

            return {
                "status": "needs_ocr",
                "document_id": document_id,
                "chunks_created": 0,
            }

        # Generate embeddings.
        embeddings = embedding_model.encode(chunks)

        # Avoid duplicate chunks if the task is retried.
        db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document_id
        ).delete(synchronize_session=False)

        # Save chunks and their embeddings.
        for chunk_text, embedding in zip(chunks, embeddings):
            db.add(
                DocumentChunk(
                    document_id=document_id,
                    chunk_text=chunk_text,
                    embedding=embedding.tolist(),
                )
            )

        document.status = "completed"
        db.commit()

        # Invalidate cached RAG answers after successful indexing.
        try:
            for cache_key in redis_client.scan_iter(
                match="rag_query:*",
                count=100,
            ):
                redis_client.delete(cache_key)
        except Exception:
            logger.exception("Query cache invalidation failed")

        logger.info(
            "Document %s processed successfully with %s chunks",
            document_id,
            len(chunks),
        )

        return {
            "status": "completed",
            "document_id": document_id,
            "chunks_created": len(chunks),
        }

    except Exception:
        db.rollback()
        logger.exception(
            "Background processing failed for document %s",
            document_id,
        )
        raise

    finally:
        db.close()
