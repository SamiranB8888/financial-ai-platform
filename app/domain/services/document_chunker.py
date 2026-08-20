from app.domain.entities.document_chunk import DocumentChunk
from app.domain.entities.document_page import DocumentPage


class DocumentChunker:

    def chunk_pages(
        self,
        pages: list[DocumentPage],
        *,
        max_chunk_size: int = 500,
        overlap: int = 50,
    ) -> list[DocumentChunk]:

        if max_chunk_size <= 0:
            raise ValueError("max_chunk_size must be greater than zero.")

        if overlap < 0:
            raise ValueError("overlap cannot be negative.")

        if overlap >= max_chunk_size:
            raise ValueError("overlap must be less than max_chunk_size.")

        chunks: list[DocumentChunk] = []

        for page in pages:
            chunks.extend(
                self._chunk_page_text(
                    page,
                    max_chunk_size=max_chunk_size,
                    overlap=overlap,
                )
            )

        return chunks

    def _chunk_page_text(
        self,
        page: DocumentPage,
        *,
        max_chunk_size: int,
        overlap: int,
    ) -> list[DocumentChunk]:

        page_text = page.text
        chunks: list[DocumentChunk] = []
        start_offset = 0
        chunk_index = 0

        while start_offset < len(page_text):
            end_offset = min(start_offset + max_chunk_size, len(page_text))

            if end_offset < len(page_text):
                boundary = page_text.rfind(" ", start_offset, end_offset)
                if boundary > start_offset:
                    end_offset = boundary

            chunk_text = page_text[start_offset:end_offset]

            if not chunk_text and end_offset < len(page_text):
                end_offset = min(start_offset + max_chunk_size, len(page_text))
                chunk_text = page_text[start_offset:end_offset]

            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        chunk_id=(
                            f"{page.source_id}:{page.page_number}:{chunk_index}"
                        ),
                        source_id=page.source_id,
                        page_number=page.page_number,
                        chunk_index=chunk_index,
                        text=chunk_text,
                        start_offset=start_offset,
                        end_offset=end_offset,
                    )
                )
                chunk_index += 1

            if end_offset >= len(page_text):
                break

            next_start = end_offset - overlap
            if next_start <= start_offset:
                next_start = end_offset

            start_offset = next_start

        return chunks
