import os
from google import genai
from google.genai import types
import time
from google.genai.errors import APIError

def send_with_retry(chat, message, retries=3, delay=2):
    for attempt in range(retries):
        try:
            return chat.send_message(message)
        except APIError as e:
            if e.code == 503 and attempt < retries - 1:
                time.sleep(delay * (attempt + 1))
            else:
                raise

class AIStudyBuddy:
    """
    The core AI engine, updated to handle both one-off requests and multi-turn chat.
    """
    def __init__(self, model_name='gemini-3.5-flash-lite'):
        self.model = model_name
        self.client = None
        self.chat_session = None # New attribute to hold the active chat
        
        # 🔑 KEY PLACEMENT: Using os.getenv is safer for production.
        api_key = os.getenv("GEMINI_API_KEY") 
        if not api_key:
            # Placeholder for the key you provided earlier.
            api_key = "AQ.Ab8RN6IgO4K0w48ggfnONJFV8vnFs-XKWWvFBbnT8s4qgo90yQ"

        if not api_key:
            print("Error: API key is missing. Cannot initialize the client.")
            return

        try:
            self.client = genai.Client(api_key=api_key)
        except Exception as e:
            print(f"Error initializing Gemini client: {e}")
            self.client = None

    def _generate_response(self, system_instruction: str, user_prompt: str) -> str:
        # Helper for single-turn calls (Explainer, Summarizer, Quiz)
        if not self.client:
            return "Error: Client not initialized. Check API key."

        config = types.GenerateContentConfig(
            system_instruction=system_instruction
        )
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=user_prompt,
                config=config
            )
            return response.text
        except Exception as e:
            return f"An API error occurred: {e}"

    # ------------------------------------------------------------------
    # --- NEW METHODS FOR CONVERSATIONAL CHATBOT ---
    # ------------------------------------------------------------------

    def start_chat(self, topic: str):
        """
        Initializes a new, stateful chat session focused on a specific topic.
        """
        if not self.client:
            return "Error: Client not initialized. Cannot start chat."

        # The system instruction guides the chatbot's personality and role
        chat_system_instruction = (
            f"You are a friendly and patient study tutor focused on the topic: {topic}. "
            "You must use the chat history to provide accurate, relevant, and follow-up answers. "
            "Keep your explanations simple and encouraging."
        )

        config = types.GenerateContentConfig(
            system_instruction=chat_system_instruction
        )

        # Create the chat session
        self.chat_session = self.client.chats.create(
            model=self.model,
            config=config
        )
        return (f"Chat started! I'm ready to discuss **{topic}**. "
                "Ask me a question or ask for a simple explanation.")

    def send_chat_message(self, message: str) -> str:
        """
        Sends a message to the active chat session and returns the model's response.
        """
        if not self.chat_session:
            return "Error: Chat session not started. Please start a new chat first."

        try:
            response = self.chat_session.send_message(message)
            return response.text
        except Exception as e:
            return f"An error occurred while sending message: {e}"

    def get_chat_history(self):
        """Retrieves the history of the current chat session."""
        if not self.chat_session:
            return []
        
        history_list = []
        for message in self.chat_session.get_history():
            # Format the history for display in the UI
            role = message.role.capitalize()
            text = message.parts[0].text
            history_list.append((role, text))
        return history_list
    
    # ------------------------------------------------------------------
    # --- EXISTING ONE-OFF METHODS (RETAINED) ---
    # ------------------------------------------------------------------

    # (Your existing explain_concept, summarize_notes, and generate_quiz methods remain here)

    def explain_concept(self, topic: str, target_level: str = "a high school student") -> str:
        # ... (same logic as before)
        system_instruction = ("You are an expert tutor. Your goal is to explain complex concepts "
                              "in the simplest, clearest terms possible. Use analogies and metaphors "
                              "relevant to the topic to make it relatable. The explanation should be "
                              "concise but complete, suitable for a student.")
        user_prompt = (f"Explain the concept of '{topic}'. "
                       f"Keep the language simple enough for {target_level}.")
        return self._generate_response(system_instruction, user_prompt)


    def summarize_notes(self, notes: str, format_style: str = "bullet points") -> str:
        # ... (same logic as before)
        system_instruction = ("You are a professional academic summarizer. Read the provided text "
                              "and extract only the main ideas, key terms, and most critical facts. "
                              "The summary must be accurate and significantly shorter than the original.")
        user_prompt = (f"Summarize the following study notes in the form of **{format_style}**:\n\n"
                       f"---NOTES START---\n{notes}\n---NOTES END---")
        return self._generate_response(system_instruction, user_prompt)


    def generate_quiz(self, content: str, count: int = 5, output_type: str = "quiz") -> str:
        # ... (same logic as before)
        if output_type.lower() == 'quiz':
            system_instruction = ("You are a quiz master. Generate challenging multiple-choice questions (MCQs) "
                                  "based on the provided content. Each question should have one correct answer "
                                  "and three plausible distractors. Provide an answer key at the end.")
            prompt_modifier = f"Generate {count} multiple-choice questions"
        
        elif output_type.lower() == 'flashcards':
            system_instruction = ("You are a flashcard generator. Create effective question-and-answer pairs "
                                  "based on the provided content. Format the output clearly with 'Front:' and 'Back:' "
                                  "labels for each card.")
            prompt_modifier = f"Generate {count} flashcards (Front: Question, Back: Answer)"
            
        else:
            return "Invalid output_type. Please use 'quiz' or 'flashcards'."

        user_prompt = (f"{prompt_modifier} based on the following content:\n\n"
                       f"---CONTENT---\n{content}\n---CONTENT---")
        return self._generate_response(system_instruction, user_prompt)
