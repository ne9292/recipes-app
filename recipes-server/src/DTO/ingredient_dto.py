from dataclasses import dataclass

@dataclass
class IngredientDTO:
    product: str     # שם המוצר, לדוגמה "קמח"
    amount: float    # כמות, לדוגמה 1.5
    unit: str        # יחידת מידה, לדוגמה "כוס"