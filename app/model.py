import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from app.config import SYSTEM_PROMPT, MAX_NEW_TOKENS, CONTEXT_LENGTH, TEMPERATURE, TOP_P
import logging

logging.basicConfig(level=logging.INFO)

class QwenModel:
    def __init__(self):
        logging.info("Loading tokenizer and model...")
        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct", trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(
            "Qwen/Qwen2.5-7B-Instruct",
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True
        )
        self.model.eval()
        logging.info("Model loaded successfully on device: %s", self.model.device)

    def generate(self, prompt: str) -> str:
        logging.info("Generating response for prompt: %s", prompt)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ]

        input_text = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        logging.debug("Formatted input text: %s", input_text)

        inputs = self.tokenizer(input_text, return_tensors="pt", truncation=True, max_length=CONTEXT_LENGTH)
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}

        with torch.no_grad():
            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=MAX_NEW_TOKENS,
                do_sample=True,
                temperature=TEMPERATURE,
                top_p=TOP_P,
            )

        output = self.tokenizer.decode(output_ids[0], skip_special_tokens=True)
        logging.info("Generated output: %s", output)
        return output

model_instance = QwenModel()
