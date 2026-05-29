import re
from pypdf import PdfReader
from typing import List, Tuple

def extract_sections_by_headers(pdf_path: str, target_headers: List[str]) -> str:
    """
    Повертає текст із PDF, об'єднуючи вміст розділів, заголовки яких містяться в target_headers.
    Кожен розділ береться від свого заголовка до наступного заголовка того ж або вищого рівня.
    """
    reader = PdfReader(pdf_path)
    full_text = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            full_text.append(text)
    full_text = "\n".join(full_text)

    # Розбиваємо текст на рядки та шукаємо заголовки
    lines = full_text.splitlines()
    collected_lines = []
    in_target_section = False
    current_section_text = []
    
    # Патерн для виявлення заголовків: цифра.цифра пробіл текст (можуть бути варіації)
    header_pattern = re.compile(r'^\s*(\d+(?:\.\d+)*)\s+(.+)$')
    
    # Нормалізуємо цільові заголовки: видаляємо зайві пробіли, порівнюємо в нижньому регістрі
    target_norm = [h.strip().lower() for h in target_headers]
    
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        
        match = header_pattern.match(stripped)
        if match:
            number_part = match.group(1)
            title_part = match.group(2).strip().lower()
            # Перевіряємо, чи є цей заголовок серед цільових (повне співпадіння або часткове)
            full_header = f"{number_part} {title_part}".lower()
            is_target = any(full_header.startswith(th) or th in full_header for th in target_norm)
            
            if is_target:
                # Починаємо новий розділ
                if current_section_text:
                    collected_lines.extend(current_section_text)
                current_section_text = [line]
                in_target_section = True
            else:
                # Інший заголовок – завершуємо поточний розділ, якщо він був
                if in_target_section:
                    collected_lines.extend(current_section_text)
                    current_section_text = []
                    in_target_section = False
                # Продовжуємо пошук
        else:
            if in_target_section:
                current_section_text.append(line)
    
    # Додаємо останній розділ
    if current_section_text:
        collected_lines.extend(current_section_text)
    
    return "\n".join(collected_lines)

def extract_relevant_sections(pdf_path: str) -> str:
    """
    Витягує ключові розділи з протоколу NEOD001-CL002.
    """
    target_headers = [
        "4.1 Inclusion Criteria",
        "4.2 Exclusion Criteria",
        "7.1 Study Visits and Assessments",
        "7.1.1 First Screening Visit",
        
        "7.3 Laboratory Evaluations",
        "7.4 Peripheral Neuropathy Assessment",
        "7.5 6-Minute Walk Test",
        "7.6 Liver Imaging",
        "9 ADVERSE EVENTS",
        "9.1 Definitions",
        "9.2 Recording of Adverse Events",
        "9.3 Assessment of AEs: Severity",
        "9.4 Assessment of AEs: Relationship to Study Drug",
        "6.5 Dosage, Administration, and Schedule",
        "6.5.1 Study Drug",
        "6.5.2 Study Drug Premedication",
        "6.5.3 Standard of Care Chemotherapy"
        # Додайте інші заголовки за потреби
    ]
    
    combined = extract_sections_by_headers(pdf_path, target_headers)
    print(f"Extracted {len(combined)} characters from sections: {target_headers}")
    if not combined.strip():
        raise ValueError("Не вдалося витягти жодного релевантного тексту з PDF.")
    return combined