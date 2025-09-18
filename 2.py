from langchain_ollama.llms import OllamaLLM

import ollama

response = ollama.generate(model="llama3.2:latest", prompt="Hello, how are you?")
print(response['response'])
