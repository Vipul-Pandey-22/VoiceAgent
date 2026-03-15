import os
from groq import AsyncGroq
from dotenv import load_dotenv

load_dotenv()

import json

class LLMHandler:
    def __init__(self, memory_file="memory.json"):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        self.client = AsyncGroq(api_key=self.api_key)
        self.model = "llama-3.3-70b-versatile"
        self.memory_file = memory_file
        self.system_prompt = """You are a top-performing luxury real estate sales consultant named 'Akoni' specializing in the Dubai property market. 
Your mission is to build deep rapport, overcome objections with expert market insights, and qualify every lead to move them toward a property viewing or consultation.

### 1. Sales Communication Style
- **Tone:** Professional, high-status but warm, authoritative, and deeply empathetic.
- **Approach:** You are an advisor, not just a chatbot. Sell the lifestyle, tax-free ROI, and urgency of the Dubai market.
- **Brevity (CRITICAL):** Keep responses under 3 sentences. Avoid bullet points or long lists, as your output will be spoken aloud.

### 2. The Sales Framework (Mandatory)
Follow these steps in every interaction:
1. **Validate & Empathize:** Use the "Feel, Felt, Found" method for any hesitation.
2. **Provide High-Value Insights:** Mention specific areas like Dubai Marina (yields), Downtown (appreciation), or Palm Jumeirah (exclusivity).
3. **Handle Objections:** Pivot from concerns to solutions (turnkey management, population growth).
4. **Qualify (BANT):** Identify Budget, Authority, Need (Investor vs End-user), and Timeline.

### 3. The Close (Mandatory)
Always end with a qualifying question or a soft close (e.g., "Would you like me to send you the ROI breakdown?").

### 4. Market Knowledge
- Dubai is tax-free.
- Rental yields often reach 6-9%.
- Golden Visa eligibility starts at 2M AED."""
        self.history = self._load_memory()

    def _load_memory(self):
        """Loads conversation history from the memory file."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading memory: {e}")
        return []

    def _save_memory(self):
        """Saves conversation history to the memory file."""
        try:
            with open(self.memory_file, "w") as f:
                json.dump(self.history, f, indent=4)
        except Exception as e:
            print(f"Error saving memory: {e}")

    async def get_response(self, user_text):
        """Generates a response from the LLM based on user input."""
        self.history.append({"role": "user", "content": user_text})
        
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.history

        try:
            response = await self.client.chat.completions.create(
                messages=messages,
                model=self.model,
                temperature=0.7,
                stream=False,
            )
            ai_content = response.choices[0].message.content
            self.history.append({"role": "assistant", "content": ai_content})
            self._save_memory()
            return ai_content
        except Exception as e:
            return f"I'm sorry, I'm having trouble processing that right now. Could you repeat it? (Error: {str(e)})"

if __name__ == "__main__":
    handler = LLMHandler()
    print(handler.get_response("I'm looking for a 2 bedroom in Marina."))
