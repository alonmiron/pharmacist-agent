# Multi-Step Conversation Flow Examples

This document provides visual diagrams of various multi-step conversation flows in the Farmacy AI Agent system.

---

## Example 1: Simple Stock Check (Single-Step)

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "Do you have Aspirin?"                                          │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: search_inventory                                  │
│ Parameters: { "name": "Aspirin" }                               │
│ Result: { "status": "found", "name": "Aspirin", "stock": 50 }  │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Yes, we have Aspirin in stock. We currently have 50 units     │
│ available."                                                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 2: Prescription Required Flow (Multi-Step)

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "Can I buy Amoxicillin?"                                        │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: get_medication_prescription_status                │
│ Parameters: { "medication_name": "Amoxicillin" }                │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "medication": "Amoxicillin",                                  │
│   "requires_prescription": true                                 │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Amoxicillin requires a prescription. May I have your User ID  │
│ to verify if you have a valid prescription?"                   │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "U1"                                                            │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #2: verify_prescription                               │
│ Parameters: {                                                   │
│   "user_id": "U1",                                              │
│   "medication_name": "Amoxicillin"                              │
│ }                                                               │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "user_id": "U1",                                              │
│   "user_name": "John Doe",                                      │
│   "medication": "Amoxicillin",                                  │
│   "has_prescription": true                                      │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Great! John Doe, you have a valid prescription for            │
│ Amoxicillin. You can proceed with the purchase."               │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 3: Stock Check + Prescription Verification (Complex Multi-Step)

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "Do you have Lisinopril? Can I get it?"                         │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: search_inventory                                  │
│ Parameters: { "name": "Lisinopril" }                            │
│ Result: {                                                       │
│   "status": "found",                                            │
│   "name": "Lisinopril",                                         │
│   "stock": 30                                                   │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #2: get_medication_prescription_status                │
│ Parameters: { "medication_name": "Lisinopril" }                 │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "medication": "Lisinopril",                                   │
│   "requires_prescription": true                                 │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Yes, we have Lisinopril in stock (30 units available).        │
│ However, it requires a prescription. May I have your User ID   │
│ to verify your prescription?"                                  │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "My ID is U2"                                                   │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #3: verify_prescription                               │
│ Parameters: {                                                   │
│   "user_id": "U2",                                              │
│   "medication_name": "Lisinopril"                               │
│ }                                                               │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "user_id": "U2",                                              │
│   "user_name": "Jane Smith",                                    │
│   "medication": "Lisinopril",                                   │
│   "has_prescription": true                                      │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Perfect! Jane Smith, you have a valid prescription for        │
│ Lisinopril. The medication is in stock and ready for purchase."│
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 4: Fuzzy Matching + Clarification Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "Do you have Ibuprofin?" (typo: should be "Ibuprofen")         │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: search_inventory                                  │
│ Parameters: { "name": "Ibuprofin" }                             │
│ Result: {                                                       │
│   "status": "ambiguous",                                        │
│   "message": "Product 'Ibuprofin' not found. Did you mean      │
│              'Ibuprofen'?",                                     │
│   "candidates": ["Ibuprofen"]                                   │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "I couldn't find 'Ibuprofin' in our inventory. Did you mean    │
│ 'Ibuprofen'? Would you like me to check that instead?"         │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "Yes, Ibuprofen please"                                         │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #2: search_inventory                                  │
│ Parameters: { "name": "Ibuprofen" }                             │
│ Result: {                                                       │
│   "status": "found",                                            │
│   "name": "Ibuprofen",                                          │
│   "stock": 100                                                  │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Yes, we have Ibuprofen in stock with 100 units available."    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 5: Medication Information Request

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "What are the active ingredients in Tylenol?"                  │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: get_medication_info                               │
│ Parameters: { "name": "Acetaminophen" }                         │
│ (Agent translates brand "Tylenol" to generic "Acetaminophen")  │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "name": "Acetaminophen",                                      │
│   "active_ingredients": ["Acetaminophen"],                      │
│   "dosage": "500mg",                                            │
│   "usage": "Pain reliever and fever reducer",                  │
│   "requires_prescription": false,                               │
│   "drug_interactions": ["Warfarin", "Alcohol"]                 │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Tylenol contains the active ingredient Acetaminophen.         │
│ It's typically available in 500mg doses and is used as a pain  │
│ reliever and fever reducer. It does not require a prescription.│
│ Note: It may interact with Warfarin and Alcohol."              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 6: Drug Interaction Check

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "Can I take Aspirin with Warfarin?"                            │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: check_drug_interactions                           │
│ Parameters: { "medication_name": "Aspirin" }                    │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "medication": "Aspirin",                                      │
│   "drug_interactions": ["Warfarin", "Ibuprofen", "Alcohol"],   │
│   "has_interactions": true                                      │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #2: check_drug_interactions                           │
│ Parameters: { "medication_name": "Warfarin" }                   │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "medication": "Warfarin",                                     │
│   "drug_interactions": ["Aspirin", "Acetaminophen"],           │
│   "has_interactions": true                                      │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "⚠️ WARNING: Aspirin and Warfarin have known drug interactions.│
│ Both medications can affect blood clotting, and taking them    │
│ together may increase the risk of bleeding. You MUST consult   │
│ your doctor before combining these medications."               │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 7: All User Prescriptions Query

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "What medications am I prescribed? My ID is U1"                │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: get_all_prescriptions                             │
│ Parameters: { "user_id": "U1" }                                 │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "user_id": "U1",                                              │
│   "user_name": "John Doe",                                      │
│   "prescriptions": [                                            │
│     "Amoxicillin",                                              │
│     "Lisinopril",                                               │
│     "Metformin"                                                 │
│   ],                                                            │
│   "count": 3                                                    │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "Hello John Doe! You have 3 active prescriptions:              │
│ 1. Amoxicillin (אמוקסיצילין)                                   │
│ 2. Lisinopril (ליזינופריל)                                      │
│ 3. Metformin (מטפורמין)                                         │
│                                                                 │
│ Would you like information about any of these medications?"    │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 8: Hebrew Language + Brand Name Translation

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "יש לכם אדוויל?" (Hebrew: "Do you have Advil?")               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT PROCESSING                                                │
│ - Detects Hebrew language                                      │
│ - Translates "אדוויל" (Advil) → "Ibuprofen" (generic name)     │
│ - Database only contains English entries                       │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: search_inventory                                  │
│ Parameters: { "name": "Ibuprofen" }                             │
│ Result: {                                                       │
│   "status": "found",                                            │
│   "name": "Ibuprofen",                                          │
│   "stock": 100                                                  │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE (in Hebrew)                                      │
│ "כן, יש לנו איבופרופן (Ibuprofen) במלאי. יש לנו 100 יחידות    │
│ זמינות."                                                        │
│                                                                 │
│ Translation: "Yes, we have Ibuprofen in stock. We have 100     │
│ units available."                                              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 9: Search by Active Ingredient

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "What medications do you have with Acetaminophen?"             │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: search_inventory_by_active_ingredient             │
│ Parameters: { "active_ingredient": "Acetaminophen" }            │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "medications": ["Acetaminophen", "Percocet"],                │
│   "count": 2                                                    │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "We have 2 medications containing Acetaminophen:               │
│ 1. Acetaminophen (OTC)                                          │
│ 2. Percocet (Requires Prescription)                            │
│                                                                 │
│ Would you like more information about either of these?"        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Example 10: No Prescription Available (Denial Flow)

```
┌─────────────────────────────────────────────────────────────────┐
│ USER PROMPT                                                     │
│ "Can I buy Percocet? My ID is U3"                              │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #1: get_medication_prescription_status                │
│ Parameters: { "medication_name": "Percocet" }                   │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "medication": "Percocet",                                     │
│   "requires_prescription": true                                 │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ TOOL CALL #2: verify_prescription                               │
│ Parameters: {                                                   │
│   "user_id": "U3",                                              │
│   "medication_name": "Percocet"                                 │
│ }                                                               │
│ Result: {                                                       │
│   "status": "success",                                          │
│   "user_id": "U3",                                              │
│   "user_name": "Bob Johnson",                                   │
│   "medication": "Percocet",                                     │
│   "has_prescription": false                                     │
│ }                                                               │
└─────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│ AGENT RESPONSE                                                  │
│ "I'm sorry, Bob Johnson. Percocet requires a prescription, and │
│ I don't see one on file for you. Please consult your doctor to │
│ obtain a prescription if you need this medication."            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Flow Patterns Summary

### Pattern 1: Direct Answer (1 tool call)
- User asks simple question → Tool call → Response

### Pattern 2: Sequential Discovery (2+ tool calls, linear)
- User asks complex question → Tool call 1 → Tool call 2 → Response

### Pattern 3: Clarification Required (multi-turn)
- User asks question → Tool call → Agent asks for info → User provides → Tool call → Response

### Pattern 4: Fuzzy Matching Recovery
- User asks question → Tool finds ambiguity → Agent suggests alternatives → User confirms → Tool call → Response

### Pattern 5: Multi-Verification Chain
- User asks to purchase → Check if RX required → Ask for ID → Verify prescription → Check stock → Response

---

## Key Design Principles

1. **Always Check Tools First**: Agent must call tools even if it "knows" the answer
2. **Follow Protocols**: Specific order of operations (e.g., check stock before prescription)
3. **Multi-language Support**: Translate/transliterate before calling English-only database
4. **Safety First**: Never provide medical advice, only factual information
5. **Graceful Degradation**: Handle typos, brand names, and Hebrew input
6. **Context Preservation**: Remember user ID throughout conversation


