"""Load a model once and generate answers for batches of chat prompts."""
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from secslm.common.config import get_secret
from secslm.common.logging_utils import get_logger

log = get_logger("runner")


class ModelRunner:
    def __init__(self, spec: dict, model_path: str | None = None):
        """spec: one entry from config/models.yaml. model_path: load from a local folder instead
        (used later for fine-tuned models)."""
        self.spec = spec
        source = model_path or spec["hf_id"]
        revision = None if model_path else spec["revision"]
        token = get_secret("HF_TOKEN")

        self.tokenizer = AutoTokenizer.from_pretrained(source, revision=revision, token=token)
        self.tokenizer.padding_side = "left"   # decoder-only models must be padded on the left
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        kwargs = {"dtype": torch.bfloat16, "device_map": "auto", "token": token, "revision": revision}
        if spec.get("load_in_4bit"):
            from transformers import BitsAndBytesConfig
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16)

        start = time.time()
        self.model = AutoModelForCausalLM.from_pretrained(source, **kwargs)
        self.model.eval()
        log.info("Loaded %s in %.0fs on %s", spec["name"], time.time() - start, self.model.device)

    def render(self, messages: list[dict]) -> str:
        """Apply the model's own chat template. Some templates reject a system message:
        then we fold the system text into the user message."""
        try:
            return self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        except Exception:
            system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
            rest = [dict(m) for m in messages if m["role"] != "system"]
            rest[0]["content"] = f"{system}\n\n{rest[0]['content']}"
            return self.tokenizer.apply_chat_template(rest, tokenize=False, add_generation_prompt=True)

    def count_tokens(self, messages: list[dict]) -> int:
        return len(self.tokenizer(self.render(messages), add_special_tokens=False)["input_ids"])

    @torch.inference_mode()
    def generate(self, batch: list[list[dict]], max_new_tokens: int) -> tuple[list[dict], float]:
        """Generate one answer per prompt. Returns (results, seconds for the whole batch)."""
        prompts = [self.render(m) for m in batch]
        enc = self.tokenizer(prompts, return_tensors="pt", padding=True, add_special_tokens=False)
        enc = {k: v.to(self.model.device) for k, v in enc.items()}

        if torch.cuda.is_available():
            torch.cuda.synchronize()
        start = time.time()
        out = self.model.generate(
            **enc,
            max_new_tokens=max_new_tokens,
            do_sample=False,                        # greedy: the same input always gives the same output
            temperature=None, top_p=None, top_k=None,
            pad_token_id=self.tokenizer.pad_token_id,
        )
        if torch.cuda.is_available():
            torch.cuda.synchronize()
        seconds = time.time() - start

        prompt_len = enc["input_ids"].shape[1]       # same for every row because of left padding
        results = []
        for row in range(out.shape[0]):
            new_tokens = out[row, prompt_len:]
            new_tokens = new_tokens[new_tokens != self.tokenizer.pad_token_id]
            results.append({
                "text": self.tokenizer.decode(new_tokens, skip_special_tokens=True),
                "input_tokens": int(enc["attention_mask"][row].sum()),
                "output_tokens": int(new_tokens.shape[0]),
            })
        return results, seconds
