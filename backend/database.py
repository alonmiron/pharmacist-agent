USERS = [
    {"id": "U1", "name": "Alice Cohen", "prescriptions": ["Amoxicillin", "Paracetamol"]},
    {"id": "U2", "name": "Bob Levy", "prescriptions": ["Ibuprofen"]},
    {"id": "U3", "name": "Charlie Goldberg", "prescriptions": ["Lisinopril", "Metformin"]},
    {"id": "U4", "name": "Dana Mizrahi", "prescriptions": []},
    {"id": "U5", "name": "Eli Katz", "prescriptions": ["Amoxicillin"]},
    {"id": "U6", "name": "Fiona Bar", "prescriptions": ["Ventolin"]},
    {"id": "U7", "name": "George Dayan", "prescriptions": ["Paracetamol"]},
    {"id": "U8", "name": "Hannah Sivan", "prescriptions": ["Ibuprofen", "Lisinopril"]},
    {"id": "U9", "name": "Isaac Nir", "prescriptions": []},
    {"id": "U10", "name": "Julia Amit", "prescriptions": ["Metformin"]},
    {
        "id": "U11", 
        "name": "Zahara Ofir", 
        "prescriptions": [
            "Trazodone HCL", "Lorivan", "Betmiga", "Circadin", 
            "Escitalopram", "Foradil", "Quetiapine", "Lamotrigine", 
            "Vitamin D3", "Nexium", "Euthyrox", "Combigan", 
            "Uramox", "Pilocarpine"
        ]
    }
]

MEDICATIONS = [
    {
        "name": "Amoxicillin",
        "active_ingredients": ["Amoxicillin"],
        "dosage": "500mg every 8 hours",
        "usage": "Take with water, can be with or without food. Complete the full course.",
        "requires_prescription": True,
        "stock": 50,
        "drug_interactions": ["Allopurinol (may increase rash risk)", "Warfarin (may increase bleeding risk)", "Methotrexate (may increase toxicity)"]
    },
    {
        "name": "Paracetamol",
        "active_ingredients": ["Acetaminophen"],
        "dosage": "500mg-1000mg every 4-6 hours as needed",
        "usage": "Do not exceed 4000mg in 24 hours. May take with food.",
        "requires_prescription": False,
        "stock": 120,
        "drug_interactions": ["Warfarin (long-term use may increase bleeding)", "Alcohol (increases liver toxicity risk)", "Other drugs containing Paracetamol (risk of overdose)"]
    },
    {
        "name": "Ibuprofen",
        "active_ingredients": ["Ibuprofen"],
        "dosage": "200mg-400mg every 4-6 hours",
        "usage": "Take with food or milk to avoid stomach upset.",
        "requires_prescription": False,
        "stock": 85,
        "drug_interactions": ["Aspirin (reduces heart protection)", "Warfarin/Blood thinners (increases bleeding risk)", "Lithium", "Methotrexate"]
    },
    {
        "name": "Nurofen",
        "active_ingredients": ["Ibuprofen"],
        "dosage": "200mg-400mg every 4-6 hours",
        "usage": "Take with water. Take with food if it upsets your stomach.",
        "requires_prescription": False,
        "stock": 120,
        "drug_interactions": ["Aspirin (reduces heart protection)", "Warfarin/Blood thinners (increases bleeding risk)", "Lithium", "Methotrexate"]
    },
    {
        "name": "Lisinopril",
        "active_ingredients": ["Lisinopril"],
        "dosage": "10mg once daily",
        "usage": "Take at the same time each day. May be taken with or without food.",
        "requires_prescription": True,
        "stock": 30,
        "drug_interactions": ["Potassium supplements (risk of hyperkalemia)", "NSAIDs (may reduce efficacy/kidney function)", "Lithium", "Diuretics"]
    },
    {
        "name": "Metformin",
        "active_ingredients": ["Metformin hydrochloride"],
        "dosage": "500mg twice daily",
        "usage": "Take with meals to reduce gastrointestinal side effects.",
        "requires_prescription": True,
        "stock": 45,
        "drug_interactions": ["Iodinated contrast media (kidney risk)", "Alcohol (increases lactic acidosis risk)", "Diuretics", "Corticosteroids"]
    },
    {
        "name": "Ventolin",
        "active_ingredients": ["Salbutamol"],
        "dosage": "1-2 puffs every 4-6 hours as needed",
        "usage": "Inhale through the mouth. Shake well before use.",
        "requires_prescription": True,
        "stock": 15,
        "drug_interactions": ["Beta-blockers (may antagonize effect)", "Diuretics (may lower potassium)", "Digoxin"]
    },
    {
        "name": "Trazodone HCL",
        "active_ingredients": ["Trazodone hydrochloride"],
        "dosage": "50mg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["MAO Inhibitors", "CNS Depressants/Alcohol (increased sedation)", "SSRI/SNRI (risk of Serotonin Syndrome)", "Warfarin"]
    },
    {
        "name": "Lorivan",
        "active_ingredients": ["Lorazepam"],
        "dosage": "1mg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Opioids (risk of severe sedation/respiratory depression)", "Alcohol", "Other CNS depressants", "Probenecid"]
    },
    {
        "name": "Betmiga",
        "active_ingredients": ["Mirabegron"],
        "dosage": "25mg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Digoxin (may increase levels)", "Metoprolol/Beta-blockers (may increase levels)", "Warfarin"]
    },
    {
        "name": "Circadin",
        "active_ingredients": ["Melatonin"],
        "dosage": "2mg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Fluvoxamine (increases melatonin levels significantly)", "Warfarin (may increase bleeding)", "Benzodiazepines/Z-drugs (increased sedation)"]
    },
    {
        "name": "Escitalopram",
        "active_ingredients": ["Escitalopram"],
        "dosage": "10mg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["MAO Inhibitors", "NSAIDs/Aspirin (bleeding risk)", "Other Serotonergic drugs (Serotonin Syndrome)", "Triptans"]
    },
    {
        "name": "Foradil",
        "active_ingredients": ["Formoterol fumarate"],
        "dosage": "12mcg",
        "usage": "1 capsule per day (Inhaler)",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Beta-blockers", "Diuretics (hypokalemia risk)", "MAO Inhibitors", "TCAs (QT prolongation risk)"]
    },
    {
        "name": "Quetiapine",
        "active_ingredients": ["Quetiapine"],
        "dosage": "25mg",
        "usage": "1.5 tablets per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["CYP3A4 Inhibitors (e.g., Ketoconazole, Erythromycin)", "Phenytoin/Carbamazepine (decreases levels)", "Alcohol", "Anti-hypertensives (risk of hypotension)"]
    },
    {
        "name": "Lamotrigine",
        "active_ingredients": ["Lamotrigine"],
        "dosage": "25mg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Valproic Acid (increases lamotrigine levels significantly - rash risk)", "Carbamazepine/Phenytoin (decreases levels)", "Oral Contraceptives (may decrease levels)"]
    },
    {
        "name": "Vitamin D3",
        "active_ingredients": ["Cholecalciferol"],
        "dosage": "400 Units",
        "usage": "1 tablet per day",
        "requires_prescription": False,
        "stock": 100,
        "drug_interactions": ["Orlistat (reduces absorption)", "Corticosteroids (may reduce absorption)", "Digoxin (risk of toxicity if hypercalcemia occurs)"]
    },
    {
        "name": "Nexium",
        "active_ingredients": ["Esomeprazole"],
        "dosage": "20mg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Clopidogrel (reduces efficacy)", "Methotrexate (may increase toxicity)", "Digoxin", "Ketoconazole (reduced absorption)"]
    },
    {
        "name": "Euthyrox",
        "active_ingredients": ["Levothyroxine sodium"],
        "dosage": "50mcg",
        "usage": "1 tablet per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Calcium/Iron supplements (take 4 hours apart)", "Antacids", "Warfarin (may increase bleeding)", "Proton Pump Inhibitors"]
    },
    {
        "name": "Combigan",
        "active_ingredients": ["Brimonidine tartrate", "Timolol maleate"],
        "dosage": "Standard Ophthalmic Solution",
        "usage": "2 drops per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Oral Beta-blockers (additive effect on heart rate)", "Calcium Channel Blockers", "MAO Inhibitors", "CNS Depressants"]
    },
    {
        "name": "Uramox",
        "active_ingredients": ["Acetazolamide"],
        "dosage": "250mg",
        "usage": "4 tablets per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["High-dose Aspirin (toxicity risk)", "Phenytoin", "Lithium (increases lithium excretion)", "Diuretics (electrolyte imbalance)"]
    },
    {
        "name": "Pilocarpine",
        "active_ingredients": ["Pilocarpine"],
        "dosage": "2%",
        "usage": "4 drops per day",
        "requires_prescription": True,
        "stock": 100,
        "drug_interactions": ["Beta-blockers (conduction disturbances)", "Anticholinergics (antagonizes effects)", "Other parasympathomimetics"]
    }
]

