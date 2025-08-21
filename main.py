import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox, simpledialog
import os
import base64
import fitz  # PyMuPDF
from openai import OpenAI
from dotenv import load_dotenv
import threading
import sys
from pathlib import Path

class EssayScorerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Essay Scorer")
        self.root.geometry("800x600")

        # Load OpenAI API key (supports packaged app and user home config)
        self.api_key = self._load_api_key()
        if not self.api_key or self.api_key == "YOUR_OPENAI_API_KEY":
            # Prompt user to enter API key and save it to ~/.essay-scorer/.env
            self.api_key = self._prompt_and_persist_api_key()
            if not self.api_key:
                messagebox.showerror("API Key Error", "OpenAI API key not set. Exiting.")
                self.root.destroy()
                return
        self.client = OpenAI(api_key=self.api_key)

        # UI Elements
        self.main_frame = tk.Frame(root, padx=10, pady=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.select_button = tk.Button(self.main_frame, text="Select PDF Essay", command=self.select_pdf)
        self.select_button.pack(pady=10)

        self.file_label = tk.Label(self.main_frame, text="No file selected")
        self.file_label.pack(pady=5)

        self.results_frame = tk.Frame(self.main_frame)
        self.results_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.transcribed_text_label = tk.Label(self.results_frame, text="Transcribed Text:")
        self.transcribed_text_label.pack(anchor="w")
        self.transcribed_text = scrolledtext.ScrolledText(self.results_frame, wrap=tk.WORD, height=15)
        self.transcribed_text.pack(fill=tk.BOTH, expand=True)

        self.score_label = tk.Label(self.results_frame, text="Score and Feedback:")
        self.score_label.pack(anchor="w", pady=(10, 0))
        self.score_text = scrolledtext.ScrolledText(self.results_frame, wrap=tk.WORD, height=10)
        self.score_text.pack(fill=tk.BOTH, expand=True)

    def select_pdf(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path:
            self.file_label.config(text=os.path.basename(file_path))
            self.transcribed_text.delete(1.0, tk.END)
            self.score_text.delete(1.0, tk.END)
            self.transcribed_text.insert(tk.END, "Processing PDF... This may take a moment.")
            
            # Run processing in a separate thread to keep the GUI responsive
            thread = threading.Thread(target=self.process_pdf, args=(file_path,))
            thread.start()

    def process_pdf(self, pdf_path):
        try:
            # 1. Transcribe the PDF
            transcription = self.transcribe_pdf_with_vision(pdf_path)
            self.transcribed_text.delete(1.0, tk.END)
            self.transcribed_text.insert(tk.END, transcription)

            # 2. Score the transcribed text
            self.score_text.insert(tk.END, "Scoring essay...")
            score_and_feedback = self.score_essay(transcription)
            self.score_text.delete(1.0, tk.END)
            self.score_text.insert(tk.END, score_and_feedback)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")
            self.transcribed_text.delete(1.0, tk.END)
            self.score_text.delete(1.0, tk.END)

    def transcribe_pdf_with_vision(self, pdf_path):
        doc = fitz.open(pdf_path)
        base64_images = []
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pix = page.get_pixmap(dpi=150)
            img_bytes = pix.tobytes("png")
            base64_images.append(base64.b64encode(img_bytes).decode('utf-8'))
        
        doc.close()

        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Transcribe the text from these images of an essay."},
                        *[
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img}"}}
                            for img in base64_images
                        ],
                    ],
                }
            ],
            max_tokens=4000,
        )
        return response.choices[0].message.content

    # --- Helpers: API key management ---
    def _load_api_key(self) -> str:
        """Load OPENAI_API_KEY from multiple locations for flexibility.

        Search order:
        1) .env next to the executable (for packaged app) or next to this file (dev)
        2) ~/.essay-scorer/.env
        3) Process environment
        """
        # 1) Load from app directory
        if getattr(sys, 'frozen', False):
            base_dir = Path(sys.executable).resolve().parent
        else:
            base_dir = Path(__file__).resolve().parent
        env_paths = [base_dir / ".env", Path.home() / ".essay-scorer" / ".env"]
        for p in env_paths:
            if p.exists():
                load_dotenv(dotenv_path=p, override=True)

        # Also load any default .env in CWD as a last resort
        load_dotenv(override=False)
        return os.getenv("OPENAI_API_KEY", "").strip()

    def _prompt_and_persist_api_key(self) -> str:
        """Prompt for API key and save it under ~/.essay-scorer/.env"""
        api_key = simpledialog.askstring("OpenAI API Key", "Enter your OpenAI API key:", show='*')
        if not api_key:
            return ""
        target_dir = Path.home() / ".essay-scorer"
        target_dir.mkdir(parents=True, exist_ok=True)
        env_file = target_dir / ".env"
        # Write or update the key in the env file
        try:
            # Preserve any other lines
            existing = ""
            if env_file.exists():
                existing = env_file.read_text()
                # Remove previous OPENAI_API_KEY lines
                existing_lines = [ln for ln in existing.splitlines() if not ln.strip().startswith("OPENAI_API_KEY=")]
                existing = "\n".join(existing_lines)
            new_content = (existing + "\n" if existing else "") + f"OPENAI_API_KEY={api_key}\n"
            env_file.write_text(new_content)
        except Exception:
            # Fallback to setting env var for current process only
            pass
        os.environ["OPENAI_API_KEY"] = api_key
        return api_key

    def score_essay(self, text):
        prompt = f"""
        Please score the following essay based on the following criteria, each on a scale of 1-20:
        1.  **Comprehension**: How well does the essay demonstrate understanding of the topic?
        2.  **Organization**: Is the essay well-structured with a clear introduction, body, and conclusion?
        3.  **Clarity**: Is the writing clear, concise, and easy to understand?
        4.  **Argumentation**: How strong are the arguments and are they well-supported?
        5.  **Creativity**: Does the essay show original thought?

        Provide a score for each criterion, a total score, and detailed feedback on the essay's strengths and areas for improvement.

        Essay to score:
        ---
        {text}
        ---
        """
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.7,
        )
        return response.choices[0].message.content

if __name__ == "__main__":
    root = tk.Tk()
    app = EssayScorerApp(root)
    root.mainloop()
