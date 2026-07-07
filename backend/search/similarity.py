from backend.models.text_model import cosine_similarity


def cosine(a, b):
    return cosine_similarity(a, b)
