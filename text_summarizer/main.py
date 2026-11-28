from langchain.chat_models import init_chat_model
from dotenv import load_dotenv


load_dotenv()   

model = init_chat_model("google_genai:gemini-3.5-flash", temperature=0)

response = model.invoke("Hello, how are you?")

print(response.content)