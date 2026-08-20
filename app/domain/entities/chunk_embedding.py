from dataclasses import dataclass


@dataclass(frozen=True)
class ChunkEmbedding:
    chunk_id: str
    vector: tuple[float, ...]
    dimensions: int
    model_name: str

    def __post_init__(self):

        if self.dimensions != len(self.vector):
            raise ValueError(
                "ChunkEmbedding dimensions must match vector length: "
                f"dimensions={self.dimensions}, len(vector)={len(self.vector)}"
            )
