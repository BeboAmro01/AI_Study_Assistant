import ollama

class ChatAgent:
    def __init__(self, model="phi3:3.8b"):
        self.model = model
        # The agent's short-term memory
        self.history = [] 

    def update_memory(self, user_text, ai_text):
        self.history.append({'role': 'user', 'content': user_text})
        self.history.append({'role': 'assistant', 'content': ai_text})

    def ask(self, question, context_text=""):
        """
        Answers a question using the PDF context and conversation history.
        """
        # 1. System Persona (The Brain)
        system_prompt = (
            "You are a friendly and strict AI Tutor. "
            "You must answer questions primarily based on the provided 'Context' below. "
            "If the answer is not in the context, you may use general knowledge but mention that it is external info."
        )
        
        # 2. Context Injection (RAG)
        # We take the first 3000 chars. You can increase this if your machine is fast.
        rag_context = f"--- SOURCE MATERIAL ---\n{context_text[:3000]}\n-----------------------\n"
        
        # 3. Build the Message Chain
        messages = [{'role': 'system', 'content': system_prompt}]
        
        # Add the PDF context as a system note
        messages.append({'role': 'system', 'content': rag_context})
        
        # Add recent history (Last 4 messages) to keep context of the chat
        messages.extend(self.history[-4:])
        
        # Add the specific user question
        messages.append({'role': 'user', 'content': question})

        try:
            response = ollama.chat(model=self.model, messages=messages, stream=False)
            answer = response['message']['content']
            
            # Save to memory
            self.update_memory(question, answer)
            return answer
        except Exception as e:
            return f"❌ Chat Agent Error: {str(e)}"