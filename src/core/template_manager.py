import os

DEFAULT_TEMPLATE = """You are a professional prompt engineer. Your task is to take the following raw, spoken-language text and restructure it into a clear, well-organized prompt.

Rules:
1. Organize the content into logical sections with numbered headings
2. Use bullet points for sub-items
3. Remove filler words, repetitions, and verbal artifacts
4. Preserve ALL original intent and meaning
5. Output in the same language as the input
6. Do NOT add information that was not in the original text

Raw text:
{{TEXT}}

Structured prompt:"""


class TemplateManager:
    def __init__(self, templates_dir):
        self._templates_dir = templates_dir
        os.makedirs(templates_dir, exist_ok=True)
        self._ensure_default()

    def _ensure_default(self):
        default_path = os.path.join(self._templates_dir, "default.txt")
        if not os.path.exists(default_path):
            with open(default_path, "w", encoding="utf-8") as f:
                f.write(DEFAULT_TEMPLATE)

    def list_templates(self):
        templates = []
        for fname in os.listdir(self._templates_dir):
            if fname.endswith(".txt"):
                templates.append(fname[:-4])  # remove .txt
        return sorted(templates)

    def load_template(self, name):
        path = os.path.join(self._templates_dir, f"{name}.txt")
        if not os.path.exists(path):
            return DEFAULT_TEMPLATE
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def save_template(self, name, content):
        path = os.path.join(self._templates_dir, f"{name}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

    def delete_template(self, name):
        if name == "default":
            return False
        path = os.path.join(self._templates_dir, f"{name}.txt")
        if os.path.exists(path):
            os.remove(path)
            return True
        return False
