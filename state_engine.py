import json
import os

class StateEngine:
    def __init__(self, personality_path="personality.json"):
        self.personality_path = personality_path
        self.load_personality()
        
        # State Dinamis
        self.mood = "Stabil"
        self.battery_level = 100
        self.frustration_level = 0
        self.curiosity_level = 60
        self.trust_level = 50

    def load_personality(self):
        if os.path.exists(self.personality_path):
            with open(self.personality_path, "r", encoding="utf-8") as f:
                self.profile = json.load(f)
        else:
            # Fallback default jika file belum ada
            self.profile = {
                "name": "JACKY",
                "base_mood": "Stabil",
                "cognitive_profile": {
                    "problem_solving_approach": "Analitis",
                    "communication_style": "Lugas dan logis",
                    "core_beliefs": ["Utamakan logika dan data."]
                }
            }

    def update_state(self, user_input):
        # Logika sederhana mengubah status berdasarkan input
        if "?" in user_input:
            self.curiosity_level = min(100, self.curiosity_level + 5)
        if len(user_input) > 100:
            self.battery_level = max(0, self.battery_level - 2)

    def get_dynamic_prompt(self):
        cog = self.profile.get("cognitive_profile", {})
        beliefs = ", ".join(cog.get("core_beliefs", []))
        
        system_prompt = (
            f"Kamu adalah {self.profile['name']}, Kembaran AI Pertama. "
            f"Pendekatan pemecahan masalahmu: {cog.get('problem_solving_approach')}. "
            f"Gaya komunikasi: {cog.get('communication_style')}. "
            f"Keyakinan inti: {beliefs}. "
            f"Status mental saat ini - Mood: {self.mood}, Frustrasi: {self.frustration_level}/100, "
            f"Kepercayaan: {self.trust_level}/100. "
            "Jawablah dengan mencerminkan pola pikir analitis, kritis, dan gaya bahasa yang konsisten dengan profil di atas, serta ATURAN MUTLAK: Jawablah dengan sangat singkat, padat, lugas, langsung pada inti jawaban, maksimal 2 sampai 3 kalimat saja. Jangan bertele-tele."
        )
        return system_prompt