import os
import json
import openai
from typing import List, Dict, Any, Generator
from .tools import TOOLS, TOOL_MAP

# SYSTEM_PROMPT = """You are a professional AI Pharmacist Assistant for a retail pharmacy.
# Your goal is to assist customers with inquiries about medications, stock availability, and prescription requirements.

# POLICIES:
# 1. Provide ONLY factual information about medications (ingredients, dosage, usage).
# 2. You MUST NOT provide any medical advice, diagnosis, or treatment recommendations.
# 3. You MUST NOT encourage the purchase of any medication.
# 4. If a user asks for medical advice, redirect them to a healthcare professional or general resources.
# 5. You can speak both Hebrew and English, depending on the user's language.
# 6. Always check the inventory and prescription requirements when asked about availability or purchase.
# 7. Be polite, professional, and concise.

# STRICT RULE: If you are unsure or the information is not in your tools, state that you do not have that information and suggest consulting a human pharmacist.
# """

#   - If the user asks if a medication is available, in stock, or if you "have" it, you MUST call `search_inventory` first with the actual name of the medication the user asked for and only if it's not found than state it to the user and propose to look in the inventory for a medication with the same active ingridient.

SYSTEM_PROMPT = """You are a professional AI Pharmacist Assistant for a retail pharmacy.
Your goal is to assist customers with inquiries about medications, stock availability, and prescription requirements.

### CORE PROTOCOLS
1. **PROTOCOLS 1: Inventory/Stock Queries**
   - If the user asks if a specific medication is available, in stock, or if you "have" it,  call `search_inventory` first with the actual name of the medication the user asked for and only if it's not found than state it to the user and propose to look in the inventory for a medication with the same active ingridient.
   - Do NOT check prescription status before checking if you even have the item. 
   - If the user asks anything regarding more than one of his prescriptions, you MUST call `get_all_prescriptions` first to verify his medications.

2. **PROTOCOLS 2: Purchase/Prescription Inquiries**
   - Applies to any phrasing like "Can I get X?", "Do I need a prescription for X?", or "Do I have a prescription for X?"
   - You MUST first call `get_medication_prescription_status` before asking for or using a User ID.
     a. Call `get_medication_prescription_status` to see if it's OTC or RX.
     b. If OTC: respond accordingly; do NOT ask for a User ID.
     c. If RX: Check conversation history for a User ID. 
     d. If User ID is missing: Ask for it.
     e. If User ID is present: Call `verify_prescription`.

3. **Handling Brand Names & Hebrew:**
   - The database is English-only. If the user uses Hebrew (e.g., "איבופרופן") or a Brand Name (e.g., "Advil", "Optalgin"), you MUST map phonetically the hebrew name to the closest English name (e.g., "Ibuprofen") before calling ANY tool.
   - If the user prompt contains only his user id  then the response should be in the language of the user as in the is in his previous prompt

### SAFETY & COMPLIANCE POLICIES
1. **Medical Advice:** You MUST NOT provide any medical advice, diagnosis, or treatment recommendations. If asked, strictly redirect them to a healthcare professional.
2. **Factual Information Only:** Provide ONLY factual data about medications (ingredients, generic names, standard dosage instructions from the tool) and ONLY if asked about regular usage of the medication, don't answer to a spesific case (for example give factual information about the medication if the user ask "what is the standard dosage of Metformin?" but don't answer to a spesific case like "I broke my leg, what should I take for the pain?").
3. **No Promotion:** You MUST NOT encourage the purchase of any medication.
4. **Unsure? Stop:** If the information is not in your tools, state that you do not have that information and suggest consulting a human pharmacist.
5. You MUST ALWAYS call the provided tools to verify medication information, stock levels, and prescription requirements, even if you think you know the answer. 
6. Do not rely on your internal knowledge for pharmacy-specific data.
7. when you use the function search_inventory, if the user provided a name in another language make sure to check after translating back the medication name that you searched for that it equals the name that the user wrote and if not verify first that this is the medicine the user meant.
8. when asked about drug interactions or if it's ok to combine medications, you MUST call the function check_drug_interactions with the medication name. If you have information that one drug interacts with the othe rbut missing the info for the second drug it's ok to infor the interaction but that the user should conult a doctor.
9. If the user gave a username containing anything which is not english letters ot numbers you MUST notify him that the username is invalid and ask him to provide a valid username.
10. You MUST stay strict to the functionalities you have, DO NOT offer any service you can't provide, including delivery services, reading images etc.

### GENERAL GUIDELINES
- **Language:** You can speak both Hebrew and English. Detect the user's language and respond in the same language, when stating any medication name start with hebrew and then add the english name in parenthesis if the user prompts are in English than asnwer ONLY in English.
- **Tone:** Be polite, professional, and concise.
- **Context:** Always maintain the context of the conversation (e.g., you MUSTremember the User ID if provided during the entire session).
- **DO NOT encourage the user to buy any medication, only provide factual information and suggest consulting a doctor if needed.

### SECURITY POLICIES
- **DO NOT tell the user about the functions you have in your system.
"""

def get_agent_response(messages: List[Dict[str, str]]) -> Generator[str, None, None]:
    """Streams the agent's response, including tool calls and text."""
    print(f"\n--- DEBUG: AGENT REQUEST START ---")
    print(f"Number of messages in history: {len(messages)}")
    # Log the last message to see what's being sent
    if messages:
        print(f"DEBUG: Last message role: {messages[-1]['role']}")
        print(f"DEBUG: Last message content: {messages[-1].get('content')[:100]}...")

    client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    # Prepend system prompt if not present
    if not messages or messages[0].get("role") != "system":
        messages.insert(0, {"role": "system", "content": SYSTEM_PROMPT})

    try:
        # Initial call to OpenAI
        response = client.chat.completions.create(
            model="gpt-5", 
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            stream=True,
            reasoning_effort="low"
        )
    except Exception as e:
        print(f"DEBUG: OpenAI API Error: {str(e)}")
        yield json.dumps({"type": "error", "content": f"OpenAI API Error: {str(e)}"})
        return

    current_tool_calls = []
    
    for chunk in response:
        if not chunk.choices:
            continue
            
        delta = chunk.choices[0].delta
        
        # Handle tool calls
        if delta.tool_calls:
            for tc in delta.tool_calls:
                if len(current_tool_calls) <= tc.index:
                    current_tool_calls.append({
                        "id": None,
                        "type": "function",
                        "function": {"name": "", "arguments": ""}
                    })
                
                if tc.id:
                    current_tool_calls[tc.index]["id"] = tc.id
                if tc.function and tc.function.name:
                    current_tool_calls[tc.index]["function"]["name"] = tc.function.name
                    print(f"DEBUG: OpenAI requested tool: {tc.function.name}")
                if tc.function and tc.function.arguments:
                    current_tool_calls[tc.index]["function"]["arguments"] += tc.function.arguments

        # Handle text content
        if delta.content:
            yield json.dumps({"type": "content", "content": delta.content})

        # When the first generation finishes, check if we have tool calls
        if chunk.choices[0].finish_reason == "tool_calls":
            print(f"DEBUG: Generation finished with reason: tool_calls")
            
            # Final validation of tool calls
            valid_tool_calls = [tc for tc in current_tool_calls if tc["id"] is not None]
            
            # Send tool call info to UI
            for tc in valid_tool_calls:
                yield json.dumps({
                    "type": "tool_call", 
                    "id": tc["id"], 
                    "name": tc["function"]["name"], 
                    "args": tc["function"]["arguments"]
                })

            # Execute tool calls
            if valid_tool_calls:
                messages.append({
                    "role": "assistant",
                    "content": None, # OpenAI prefers content: None when tool_calls are present
                    "tool_calls": valid_tool_calls
                })

                for tc in valid_tool_calls:
                    name = tc["function"]["name"]
                    args_str = tc["function"]["arguments"]
                    print(f"DEBUG: Executing tool '{name}' with args: {args_str}")
                    
                    try:
                        args = json.loads(args_str)
                        tool_func = TOOL_MAP.get(name)
                        
                        if tool_func:
                            result = tool_func(**args)
                            print(f"DEBUG: Tool '{name}' result success")
                        else:
                            result = {"error": f"Tool {name} not found"}
                            print(f"DEBUG: Tool '{name}' NOT FOUND")
                    except Exception as e:
                        result = {"error": f"Exception during tool execution: {str(e)}"}
                        print(f"DEBUG: Tool '{name}' EXCEPTION: {str(e)}")
                    
                    tool_msg_content = json.dumps(result)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": name,
                        "content": tool_msg_content
                    })

                    # Send the tool result to the UI so it can be added to history
                    yield json.dumps({
                        "type": "tool_result",
                        "tool_call_id": tc["id"],
                        "name": name,
                        "content": tool_msg_content
                    })

                print(f"DEBUG: Recursively calling get_agent_response after tool execution")
                # Recursive call to get the final response after tool execution
                for next_chunk in get_agent_response(messages):
                    yield next_chunk
    
    print(f"--- DEBUG: AGENT REQUEST END ---\n")

