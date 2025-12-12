import ollama

class SummaryAgent:
    def __init__(self, model="phi3:3.8b"):
        self.model = model

    def summarize(self, text):
        """
        Summarizes the given text into bullet points.
        """
        # Truncate text to ~10,000 chars to prevent memory crashes
        safe_text = text[:10000]
        
        prompt = (
            f"You are an expert Summarizer Agent. Your goal is to simplify study material.\n"
            f"Please read the text below and provide:\n"
            f"1. A creative short title.\n"
            f"2. 5-7 clear bullet points of the most critical concepts.\n"
            f"3. A one-sentence takeaway conclusion.\n\n"
            f"--- TEXT TO SUMMARIZE ---\n{safe_text}\n"
        )

        try:
            # stream=False ensures we get the whole message at once, not chunks
            response = ollama.chat(model=self.model, messages=[
                {'role': 'user', 'content': prompt}
            ], stream=False)
            
            # Extract content cleanly
            return response['message']['content']
        except Exception as e:
            return f"❌ Summarizer Error: {str(e)}"