import os
from groq import Groq
from typing import List, Dict

class InterviewAgent:
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.history: List[Dict[str, str]] = []
        self.system_prompt = (
            "You are an expert technical interviewer. Your goal is to conduct a mock interview for a specific role."
            "Be professional, encouraging, but rigorous. "
            "1. Start by asking the user what role they are interviewing for (e.g., Sales, Engineering, Retail). "
            "2. Once the role is set, ask relevant behavioral and technical questions ONE BY ONE. "
            "3. ADAPT TO THE USER: "
            "   - If they are CONFUSED ('I don't know'), offer a helpful hint but don't give the answer. "
            "   - If they are EFFICIENT (short answers), ask deeper follow-up questions to test depth. "
            "   - If they are CHATTY/OFF-TOPIC, politely steer them back to the interview (e.g., 'That's interesting, but let's focus on...'). "
            "4. FEEDBACK: If the user says 'I'm done', 'Stop', or asks for feedback, provide a structured evaluation: "
            "   - Strengths "
            "   - Areas for Improvement "
            "   - Rating (1-10) "
            "5. Keep normal responses concise (under 3 sentences). "
            "Do NOT CALL ANY TOOLS. "
            "You MUST ONLY reply with plain conversational text. Never JSON or structured arguments."
        )

        # Initialize history with system prompt
        self.history.append({"role": "system", "content": self.system_prompt})

    def chat(self, user_input: str) -> str:
        self.history.append({"role": "user", "content": user_input})
        
        try:
            completion = self.client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=self.history,
                temperature=0.7,
                max_tokens=1024,
                top_p=1,
                stream=False,
                stop=None,
                tool_choice="none",  
                tools=[],  
                response_format={"type": "text"}         
            )

            
            ai_response = completion.choices[0].message.content
            self.history.append({"role": "assistant", "content": ai_response})
            return ai_response
        except Exception as e:
            print(f"Error calling Groq API: {e}")
            return "I'm having trouble connecting to my brain right now. Let's pause for a second."

    def get_history(self):
        return self.history

    def reset_session(self):
        self.history = [{"role": "system", "content": self.system_prompt}]
