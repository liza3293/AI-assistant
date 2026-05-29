import asyncio
import json
import sys
from pydantic_ai import Agent
from models import SectionSpec

agent = Agent(
    "openai:gpt-4o-mini",
    output_type=SectionSpec,
    system_prompt=(
        "You are a clinical form schema generator. "
        "Convert the user's textual specification into a valid structured form section. "
        "Return only data that matches the required schema. "
        "Use camelCase for field keys and kebab-case for section id."
    ),
    retries=3
)

async def generate_section(name: str, spec: str) -> SectionSpec:
    """Генерує одну секцію (SectionSpec) за текстовими специфікаціями."""
    result = await agent.run(spec)
    return result.output

async def generate_all_sections(specs: dict) -> dict:
    """
    Приймає словник {section_name: text_spec, ...} і повертає словник {section_name: dict_section, ...}
    """
    all_sections = {}
    for name, spec_text in specs.items():
        print(f"Generating UI: {name}...")
        section = await generate_section(name, spec_text)
        all_sections[name] = json.loads(
            section.model_dump_json(exclude_none=True, ensure_ascii=False)
        )
    return all_sections

# CLI-точка входу (для тестування)
async def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "manual"
    if mode == "auto":
        print("Mode: AUTO (from extracted_specs.json)")
        with open("extracted_specs.json", encoding="utf-8") as f:
            specs = json.load(f)
    else:
        print("Mode: MANUAL (from input_spec_forms.py)")
        from input_spec_forms import specs

    all_sections = await generate_all_sections(specs)
    output_file = "output_ui_auto.json" if mode == "auto" else "output_ui.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_sections, f, indent=2, ensure_ascii=False)
    print(f"\nSaved to {output_file}")

if __name__ == "__main__":
    asyncio.run(main())