import asyncio
from typing import List, Dict

class AIService:
    def __init__(self):
        # Module 6: Medical Knowledge System Prompt
        self.system_prompt = (
            "You are an AI healthcare assistant. "
            "Provide educational information only. "
            "Never diagnose. "
            "Advise consulting licensed healthcare professionals for emergencies."
        )

    def _inject_context(self, prompt: str, patient_profile: dict = None, history: List[Dict[str, str]] = None) -> str:
        """
        Module 5: Context Injection & Prompt Creation
        Combines system prompt, patient context, chat history, and the new prompt.
        """
        full_context = self.system_prompt + "\n\n"
        
        if patient_profile:
            full_context += "Patient Profile Context:\n"
            for key, value in patient_profile.items():
                if value:
                    full_context += f"- {key}: {value}\n"
            full_context += "\n"
            
        if history:
            full_context += "Conversation History:\n"
            for msg in history:
                role = "User" if msg['role'] == 'user' else "AI"
                full_context += f"{role}: {msg['message']}\n"
            full_context += "\n"
            
        full_context += f"User Query: {prompt}\nAI:"
        return full_context

    async def get_response(self, prompt: str, patient_profile: dict = None, history: List[Dict[str, str]] = None) -> str:
        # 1. Prompt Creation & Context Injection
        enriched_prompt = self._inject_context(prompt, patient_profile, history)
        
        # 2. Simulate Token counting (placeholder)
        token_count = len(enriched_prompt.split())
        print(f"DEBUG: Processing query with approx {token_count} tokens.")

        # 3. Simulate API Call to an LLM (e.g., OpenAI, Gemini, Ollama)
        await asyncio.sleep(1) 
        
        # 4. Response Cleaning (placeholder)
        raw_response = f"This is a simulated AI response to your query. Remember: I am an AI, not a doctor. Consult a licensed professional for medical advice.\n\n(Context received: {token_count} words)"
        cleaned_response = raw_response.strip()

        return cleaned_response

ai_service = AIService()
