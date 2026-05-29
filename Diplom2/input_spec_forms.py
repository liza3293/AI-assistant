specs = {

    "demographics": """
Create a form section called Demographics.
Use a two-column layout.
Collect the following patient information:
1. Patient ID - text, required
2. Age - number, required (minimum 18)
3. Sex - select, required, options: Male, Female
4. Study ID - text, required
5. Center ID - text, required
All fields are required.
""",

    "inclusion_criteria": """
Create a form section called Inclusion Criteria.
Use a one-column layout.
All fields are checkbox type and required.
Collect confirmation of the following criteria:
1. Newly diagnosed AL Amyloidosis
2. Diagnosis confirmed (biopsy or microscopy)
3. Cardiac involvement present
4. Laboratory values within eligible range
5. Blood pressure within eligible range
6. 6-Minute Walk Test result between 30 and 550 meters
7. Contraception used (if applicable)
8. Informed consent signed
All checkboxes must be checked for patient eligibility.
""",

    "exclusion_criteria": """
Create a form section called Exclusion Criteria.
Use a one-column layout.
All fields are checkbox type and required.
Collect confirmation of the following exclusion conditions.
If any checkbox is checked, the patient is not eligible:
1. Non-AL Amyloidosis diagnosed
2. Abnormal NT-proBNP level
3. Multiple myeloma present
4. Transplantation planned
5. Severe cardiac disease present
6. Active infection (HIV, Hepatitis B or C)
7. Pregnancy or breastfeeding
8. Prior conflicting treatment
9. High risk medical condition present
""",

    "laboratory": """
Create a form section called Laboratory Evaluations.
Use a two-column layout.
Collect the following lab results during study visits before infusion:
1. Hemoglobin - number, required
2. Platelets - number, required
3. Creatinine - number, required
4. Glucose - number, required
5. NT-proBNP - number, required
6. Troponin - number, required
7. ALT (Alanine Aminotransferase) - number, required
8. AST (Aspartate Aminotransferase) - number, required
9. Bilirubin - number, required
10. Urinalysis - text, required
Laboratory values must be collected before the 6-Minute Walk Test.
""",

    "vital_signs": """
Create a form section called Vital Signs.
Use a two-column layout.
Collect the following vital signs during treatment visits before infusion:
1. Systolic Blood Pressure - number, required
2. Diastolic Blood Pressure - number, required
3. Heart Rate - number, required
4. Respiratory Rate - number, required
5. Temperature - number, required
6. Weight - number, required
All fields are required.
Vital signs must be recorded before drug administration.
""",

    "ecg": """
Create a form section called ECG.
Use a one-column layout.
Collect the following ECG data:
1. ECG Date - date, required
2. ECG Result - select, required, options: Normal, Abnormal
3. Abnormality Detected - text, not required (fill only if result is Abnormal)
ECG must be performed before drug infusion.
""",

    "echocardiography": """
Create a form section called Echocardiography.
Use a two-column layout.
Collect the following cardiac measurements:
1. Ejection Fraction (%) - number, required
2. Ventricular Wall Thickness (mm) - number, required
3. Cardiac Assessment - select, required, options: Normal, Mildly Abnormal, Moderately Abnormal, Severely Abnormal
Echocardiography is performed at screening, every 3 months, and at End of Treatment.
""",

    "six_mwt": """
Create a form section called 6-Minute Walk Test.
Use section id: six-mwt
Use a one-column layout.
Collect the following test data:
1. Walk Distance (meters) - number, required
2. Test Date - date, required
3. Patient Condition - select, required, options: Stable, Unstable, Test Not Completed
The test must be performed after laboratory evaluations and before drug infusion.
Minimum interval between two screening tests is 4 days.
""",

    "questionnaire": """
Create a form section called Patient Questionnaires.
Use a one-column layout.
Collect completion status for the following validated questionnaires:
1. SF-36 Completed - select, required, options: Yes, No, Not Applicable
2. KCCQ Completed - select, required, options: Yes, No, Not Applicable
3. FACT-GOG NTX Completed - select, required, options: Yes, No, Not Applicable
All questionnaires must be completed before any other procedures at each visit.
""",

    "drug_administration": """
Create a form section called Drug Administration.
Use a two-column layout.
Collect the following drug administration data during treatment visits:
1. Dose Amount - number, required
2. Dose Unit - select, required, options: mg/kg
3. Infusion Start Time - text, required
4. Infusion End Time - text, required
5. Premedication Given - checkbox, required
6. Infusion Reactions Observed - checkbox, required
Drug infusion duration is approximately 120 minutes.
This form is completed at every treatment visit Day 1.
""",

    "adverse_event": """
Create a form section called Adverse Event.
Use a one-column layout.
Collect the following adverse event data:
1. Event Name - text, required
2. MedDRA Term Code - text, required
3. Severity - select, required, options: Grade 1, Grade 2, Grade 3, Grade 4, Grade 5
4. Serious Adverse Event - checkbox, required
5. Start Date - date, required
6. End Date - date, not required
7. Relation to Treatment - select, required, options: Related, Not Related, Possibly Related
8. Action Taken - select, required, options: None, Dose Reduction, Discontinuation
9. Outcome - select, required, options: Resolved, Ongoing, Fatal
Adverse events must be assessed at the end of every visit.
""",

}