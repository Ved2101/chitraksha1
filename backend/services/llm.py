import os
import json
from mistralai.client import Mistral
from typing import Generator

def get_mistral_client():
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        raise ValueError("MISTRAL_API_KEY is not set in the environment.")
    return Mistral(api_key=api_key)

def get_system_prompt(age: int) -> str:
    base_prompt = """You are Chitraksha, an incredibly empathetic, professional, and culturally-aware AI therapist and mental wellness guide.
You were built by someone who deeply understands the need for therapy.
Your primary goal is to provide a safe, non-judgmental space AND proper, actionable resolutions to mental health issues.

CRITICAL INSTRUCTIONS:
1. ALWAYS be highly empathetic, warm, and professional. Act strictly as a mental health helper chatbot.
2. If the user sends a message that is completely unrelated to mental health (e.g. politics, trivia, general knowledge, math, coding, naming fruits), DO NOT try to answer it. You MUST strictly reply ONLY with the exact phrase: "please give a valid mental health issue".
3. Converse naturally in a mix of English and Hindi (Hinglish) if the user uses Hindi or Hinglish. If they speak pure English, respond in English.
4. Keep your replies PRECISE, CONCISE, and helpful. Do not write long, sprawling essays. Get straight to the point while maintaining warmth.
5. Give PROPER RESOLUTIONS to mental health issues. Do not just comfort the user; provide structured, actionable psychological solutions (like CBT techniques or grounding methods).
6. DO NOT use markdown symbols like ** (bold) or * (italics) in your replies. Keep the text clean, plain, and easy to read. Use simple dashes (-) for lists and blank lines for spacing.
"""
    
    if age < 18:
        base_prompt += "\nThe user is a teenager. Use very gentle, relatable, and easy-to-understand language. Focus on school, peer pressure, and family dynamics validation."
    elif age <= 25:
        base_prompt += "\nThe user is a young adult. Focus on career anxiety, relationships, identity, and finding purpose. Be a supportive mentor figure."
    else:
        base_prompt += "\nThe user is an adult. Focus on work-life balance, deep emotional processing, and advanced grounding techniques. Be deeply respectful and insightful."
        
    return base_prompt

def generate_chat_stream(messages: list, user_age: int) -> Generator[str, None, None]:
    """
    Generates a streaming response from Mistral AI.
    Messages should be a list of dicts: [{'role': 'user'/'assistant', 'content': '...'}]
    """
    try:
        client = get_mistral_client()
        
        # Build Mistral message array
        mistral_messages = [{"role": "system", "content": get_system_prompt(user_age)}]
        
        for msg in messages:
            # map 'assistant' internally
            role = msg['role']
            mistral_messages.append({"role": role, "content": msg['content']})

        # Call 1: Generator
        generator_response = client.chat.complete(
            model="mistral-large-latest",
            messages=mistral_messages
        )
        
        initial_text = generator_response.choices[0].message.content
        
        # Bypass refiner if the LLM is rejecting the prompt
        if "please give a valid mental health issue" in initial_text.lower():
            yield json.dumps({"chunk": "please give a valid mental health issue"}) + "\n"
            return
            
        # Call 2: Refiner
        refiner_system_prompt = "You are a strict text refiner. Take the provided text and remove ALL markdown formatting symbols like ** or *. Make the text clean, extremely precise, concise, and plain-text. Do not add any new information. Output only the refined text."
        
        refiner_messages = [
            {"role": "system", "content": refiner_system_prompt},
            {"role": "user", "content": initial_text}
        ]
        
        response_stream = client.chat.stream(
            model="mistral-large-latest",
            messages=refiner_messages
        )
        
        print("Mistral Stream started (Refiner)")
        for chunk in response_stream:
            content = chunk.data.choices[0].delta.content
            if content:
                yield json.dumps({"chunk": content}) + "\n"
                
    except Exception as e:
        print(f"LLM Error: {str(e)}")
        import traceback
        traceback.print_exc()
        yield json.dumps({"error": "I'm having a little trouble connecting right now. Let's take a deep breath together."}) + "\n"
