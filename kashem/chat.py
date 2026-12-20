from __future__ import annotations

from dataclasses import dataclass
import torch

from .model import KashemLM
from .tokenizer import ByteBPETokenizer

DEFAULT_SYSTEM_PROMPT = (
    "তুমি KashemAI, একটি বাংলা-প্রাধান্যযুক্ত সহায়ক ভাষা মডেল। "
    "প্রশ্ন বুঝে প্রাসঙ্গিক উত্তর দাও। নিশ্চিত না হলে তা স্পষ্ট বলবে; তথ্য বানিয়ে বলবে না। "
    "ব্যবহারকারী অন্য ভাষা চাইলে সেই ভাষায় উত্তর দাও।"
)


@dataclass
class ChatSettings:
    max_new_tokens: int = 160
    temperature: float = 0.75
    top_k: int = 40
    top_p: float = 0.9
    repetition_penalty: float = 1.08
    history_turns: int = 6


class ChatEngine:
    def __init__(self, model: KashemLM, tokenizer: ByteBPETokenizer,
                 device: str = "cpu", settings: ChatSettings | None = None):
        self.model = model.to(device).eval()
        self.tokenizer = tokenizer
        self.device = device
        self.settings = settings or ChatSettings()
        self.end_id = tokenizer.special_to_id["<|end|>"]

    def make_prompt(self, history: list[dict[str, str]], user_text: str,
                    system_prompt: str = DEFAULT_SYSTEM_PROMPT) -> list[int]:
        if not isinstance(user_text, str):
            raise TypeError("user_text must be a string")
        if not isinstance(system_prompt, str):
            raise TypeError("system_prompt must be a string")

        # Only conversation roles are accepted from history. System instructions
        # are supplied separately and cannot be injected through a history item.
        safe_history: list[dict[str, str]] = []
        for msg in history:
            if not isinstance(msg, dict) or msg.get("role") not in {"user", "assistant"}:
                continue
            content = msg.get("content")
            if isinstance(content, str):
                safe_history.append({"role": msg["role"], "content": content})

        messages = [{"role": "system", "content": system_prompt}]
        if self.settings.history_turns > 0:
            messages.extend(safe_history[-2 * self.settings.history_turns:])
        messages.append({"role": "user", "content": user_text})
        ids: list[int] = []
        for msg in messages:
            role_token = f"<|{msg['role']}|>"
            ids.append(self.tokenizer.special_to_id[role_token])
            # Message content is always encoded literally; structural tokens are
            # inserted only by this method, never parsed from user text.
            ids.extend(self.tokenizer.encode(msg["content"]))
            ids.append(self.end_id)
        ids.append(self.tokenizer.special_to_id["<|assistant|>"])
        return ids[-self.model.config.max_seq_len:]

    @torch.inference_mode()
    def reply(self, history: list[dict[str, str]], user_text: str) -> str:
        prompt = self.make_prompt(history, user_text)
        input_ids = torch.tensor([prompt], dtype=torch.long, device=self.device)
        output = self.model.generate(
            input_ids,
            max_new_tokens=self.settings.max_new_tokens,
            temperature=self.settings.temperature,
            top_k=self.settings.top_k,
            top_p=self.settings.top_p,
            repetition_penalty=self.settings.repetition_penalty,
            stop_token_id=self.end_id,
        )[0].tolist()[len(prompt):]
        return self.tokenizer.decode(output, skip_special_tokens=True).strip()
