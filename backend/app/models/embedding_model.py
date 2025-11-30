from sentence_transformers import SentenceTransformer

_model: SentenceTransformer | None = None

def get_embedding_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("snunlp/KR-SBERT-V40K-klueNLI-augSTS")
        # 🔻 여기 한 줄 추가
        _model.embed = _model.encode      # alias
    return _model