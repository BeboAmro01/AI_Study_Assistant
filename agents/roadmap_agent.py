import ollama

class RoadmapAgent:
    def __init__(self, model="phi3:3.8b"):
        self.model = model

    def generate_plan(self, topic, material_text=""):
        """
        Generates a 4-week study schedule.
        """
        # Use a slice of the text to help shape the roadmap
        context_slice = material_text[:2000]
        
        prompt = (
            f"You are a Study Planner Agent. Create a structured 4-week study roadmap for the topic: '{topic}'.\n"
            f"Use the following source material context to tailor the plan if relevant:\n"
            f"'{context_slice}'\n\n"
            f"REQUIREMENTS:\n"
            f"- Break it down by Week 1, Week 2, Week 3, Week 4.\n"
            f"- For each week, list 3 specific learning objectives.\n"
            f"- Suggest 1 practical exercise for each week.\n"
        )

        try:
            response = ollama.chat(model=self.model, messages=[
                {'role': 'user', 'content': prompt}
            ], stream=False)
            
            return response['message']['content']
        except Exception as e:
            return f"❌ Planner Agent Error: {str(e)}"