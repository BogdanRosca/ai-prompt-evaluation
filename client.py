"""Step 1: a thin wrapper around the Claude API."""
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

PROMPT_MODEL = "claude-haiku-5-5" 
GRADER_MODEL = "claude-sonnet-5-6" 


client = Anthropic() 

if __name__ == "__main__":
   message = client.messages.create(
      model=PROMPT_MODEL,
      max_tokens=1000,
      messages=[
         {"role": "user", "content": "Explain Python list comprehensions in two sentences."}
      ],
   )

   text = "".join(block.text for block in message.content if block.type == "text")
   print(text)


