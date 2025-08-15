# user_context.py
# 1. Nutrition-focused dataclass to carry user/session state through the pipeline
#    - Includes dietary preferences, allergies, anthropometrics, medical conditions, and goals
#    - Adds utility helpers (BMI calculation and prompt formatter)

from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional


@dataclass
class UserContext:
    # 1. Identity / session
    user_id: Optional[str] = None
    session_id: Optional[str] = None

    # 2. Nutritional profile (important for nutrition expert workflows)
    age: Optional[int] = None
    sex: Optional[str] = None  # e.g., "male", "female", "other"
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    activity_level: Optional[str] = None  # e.g., "sedentary", "moderate", "active"

    # 3. Dietary constraints / preferences
    dietary_preferences: List[str] = field(default_factory=list)  # e.g., ["vegetarian", "low-carb"]
    allergies: List[str] = field(default_factory=list)            # e.g., ["peanut", "gluten"]
    intolerances: List[str] = field(default_factory=list)         # e.g., ["lactose"]

    # 4. Clinical / medical context
    medical_conditions: List[str] = field(default_factory=list)   # e.g., ["type 2 diabetes", "hypertension"]
    medications: List[str] = field(default_factory=list)          # optional meds that affect nutrition

    # 5. Goals / output preferences
    target_goal: Optional[str] = None    # e.g., "weight loss", "glycemic control"
    target_timeline_weeks: Optional[int] = None
    preferred_citation_style: Optional[str] = "APA"  # or "MLA", "Vancouver"
    response_format: Optional[str] = "report"  # e.g., "report", "summary", "bullet_points"

    # 6. Query and metadata
    current_query: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    # --------------------
    # Utility methods
    # --------------------
    def bmi(self) -> Optional[float]:
        """
        Compute BMI from height_cm and weight_kg.
        Returns None if missing data.
        """
        if self.weight_kg is None or self.height_cm is None or self.height_cm <= 0:
            return None
        height_m = self.height_cm / 100.0
        try:
            bmi_value = self.weight_kg / (height_m * height_m)
            return round(bmi_value, 2)
        except Exception:
            return None

    def summary(self) -> str:
        """
        Human-friendly one-line summary of the user context.
        """
        parts = []
        if self.age:
            parts.append(f"age {self.age}")
        if self.sex:
            parts.append(self.sex)
        if self.weight_kg:
            parts.append(f"{self.weight_kg} kg")
        if self.height_cm:
            parts.append(f"{self.height_cm} cm")
        if self.activity_level:
            parts.append(self.activity_level)
        if self.medical_conditions:
            parts.append("conditions: " + ", ".join(self.medical_conditions))
        if self.dietary_preferences:
            parts.append("prefs: " + ", ".join(self.dietary_preferences))
        return "; ".join(parts) or "No user context provided."

    def to_prompt(self, max_chars: int = 1000) -> str:
        """
        Format the nutrition context into a prompt-ready string for LLMs.
        Truncates if longer than max_chars.
        """
        ctx = {
            "age": self.age,
            "sex": self.sex,
            "weight_kg": self.weight_kg,
            "height_cm": self.height_cm,
            "bmi": self.bmi(),
            "activity_level": self.activity_level,
            "dietary_preferences": self.dietary_preferences,
            "allergies": self.allergies,
            "intolerances": self.intolerances,
            "medical_conditions": self.medical_conditions,
            "medications": self.medications,
            "target_goal": self.target_goal,
            "target_timeline_weeks": self.target_timeline_weeks,
            "preferred_citation_style": self.preferred_citation_style,
            "response_format": self.response_format,
        }
        prompt_lines = []
        for k, v in ctx.items():
            if v is None or v == []:
                continue
            prompt_lines.append(f"- {k.replace('_', ' ').capitalize()}: {v}")

        prompt = "Nutrition Context:\n" + "\n".join(prompt_lines)
        if len(prompt) > max_chars:
            prompt = prompt[: max_chars - 3] + "..."
        return prompt

    def to_dict(self) -> Dict[str, Any]:
        """
        Full dictionary representation.
        """
        return asdict(self)
