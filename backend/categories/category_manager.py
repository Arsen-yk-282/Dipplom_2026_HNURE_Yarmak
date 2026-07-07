from backend.categories.predefined_categories import CATEGORIES

class CategoryManager:
    def list_categories(self) -> list[str]:
        return CATEGORIES
