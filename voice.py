"""Offline speech for dialogue; the game remains playable if voices are absent."""
import queue
import re
import threading


class Voice:
    def __init__(self):
        self.enabled = True
        self.messages = queue.Queue(maxsize=2)
        self.worker = threading.Thread(target=self._run, daemon=True)
        self.worker.start()

    def say(self, speaker, words):
        if not self.enabled:
            return
        plain = re.sub(r'\+\d+ score!', '', words).replace('↔', ' and ')
        plain = re.sub(r'^[A-Z][A-Z ]+:\s*', '', plain)
        try:
            while not self.messages.empty():
                self.messages.get_nowait()
            self.messages.put_nowait((speaker, plain))
        except queue.Full:
            pass

    def _run(self):
        try:
            import pyttsx3
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            male = next((v.id for v in voices if 'david' in v.name.lower() or ('male' in v.name.lower() and 'female' not in v.name.lower())), None)
            female = next((v.id for v in voices if 'female' in v.name.lower() or 'zira' in v.name.lower()), None)
            women = {'Mira', 'Anika', 'Tara', 'Isha', 'Zoya', 'Meera', 'Priya', 'Farah', 'Sana', 'Leena', 'Diya'}
            while True:
                speaker, words = self.messages.get()
                first = speaker.title().split()[0]
                selected = female if first in women else male
                if selected:
                    engine.setProperty('voice', selected)
                engine.setProperty('rate', 172 if first in women else 160)
                engine.say(words)
                engine.runAndWait()
        except Exception:
            self.enabled = False
