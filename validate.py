import torch
torch.set_num_threads(1)
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load Qwen2 (The best all-rounder for Chinese)
model_name = "Qwen/Qwen2-0.5B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.float32)

def calculate_perplexity(sentence):
    encodings = tokenizer(sentence, return_tensors="pt")
    input_ids = encodings.input_ids
    
    with torch.no_grad():
        # The loss tells us how "surprised" the model is by the sentence
        outputs = model(input_ids, labels=input_ids)
        loss = outputs.loss
        
    return torch.exp(loss).item() # Lower is better

# Test it
test_sentences = ["今天天气很好", "阿斯顿发打发第三方大幅度"]
for s in test_sentences:
    print(f"Sentence: {s} | Perplexity: {calculate_perplexity(s):.2f}")
