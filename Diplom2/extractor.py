import json
from pydantic import BaseModel, Field
from pydantic_ai import Agent

# Моделі виводу агента
class FormSpec(BaseModel):
    form_name: str = Field(..., description="Name of the CRF form")
    layout: str = Field(..., description="one-column or two-column")
    fields_description: str = Field(..., description="Natural language description of all fields for this form")
    visit_context: str = Field(..., description="When this form is collected (e.g. screening, every visit, etc.)")

class ExtractedSpecs(BaseModel):
    study_name: str
    forms: list[FormSpec]

# Агент витягування
extractor = Agent(
    "openai:gpt-4o-mini",
    output_type=ExtractedSpecs,
    system_prompt=(
        "You are a clinical data analyst. "
        "You receive a clinical trial protocol text and must identify "
        "all CRF (Case Report Form) sections that need to be created. "
        "For each form, describe what fields it needs in plain English. "
        "Focus only on data collection forms — ignore administrative, "
        "statistical, or ethical sections. "
        "Extract forms for: patient demographics, inclusion criteria, exclusion criteria, "
        "laboratory, vital signs, ECG, echocardiography, "
        "six mwt, questionnaires, drug administration, adverse events."
    ),
    retries=3
)

# Конвертація в input_spec формат для генератора
def specs_to_input_spec(extracted: ExtractedSpecs) -> dict:
    """
    Перетворює результат агента в словник, де ключ – ім'я форми, значення – текстовий prompt для генерації.
    """
    specs = {}
    for form in extracted.forms:
        key = form.form_name.lower().replace(" ", "_").replace("-", "_")
        specs[key] = f"""
Create a form section called {form.form_name}.
Use a {form.layout} layout.
{form.fields_description}
Context: {form.visit_context}
"""
    return specs

# Функція для збереження проміжних результатів
def save_extraction_results(extracted: ExtractedSpecs, specs: dict):
    with open("extracted_specs.json", "w", encoding="utf-8") as f:
        json.dump(specs, f, indent=2, ensure_ascii=False)
    with open("extracted_forms_raw.json", "w", encoding="utf-8") as f:
        json.dump(extracted.model_dump(), f, indent=2, ensure_ascii=False)