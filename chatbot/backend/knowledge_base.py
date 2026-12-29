"""Structured agricultural knowledge base loader for Crops, Diseases, Soil, and Schemes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import config


class KnowledgeBase:
    """Reads verified JSON agricultural guides with language-aware search."""

    def __init__(self) -> None:
        self.crops: List[Dict] = self._load_list(config.CROPS_DATA_PATH, "crops")
        self.diseases: List[Dict] = self._load_list(config.DISEASES_DATA_PATH, "diseases")
        self.soil_guides: List[Dict] = self._load_list(config.SOIL_DATA_PATH, "soil_guide")
        self.schemes: List[Dict] = self._load_list(config.SCHEMES_DATA_PATH, "schemes")

    @staticmethod
    def _load_list(path: Path, key: str) -> List[Dict]:
        if not path.exists():
            return []
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data.get(key, [])

    @staticmethod
    def _pick(field, lang: str) -> str:
        if isinstance(field, dict):
            return str(field.get(lang) or field.get("en") or "")
        return str(field or "")

    def get_crops(self, lang: str = "en", query: str = "") -> List[Dict[str, str]]:
        q = query.strip().lower()
        result = []
        for item in self.crops:
            entry = {
                "id": item["id"],
                "name": self._pick(item["name"], lang),
                "name_en": self._pick(item["name"], "en"),
                "season": self._pick(item["season"], lang),
                "climate": self._pick(item["climate"], lang),
                "soil": self._pick(item["soil"], lang),
                "irrigation": self._pick(item["irrigation"], lang),
                "fertilizer": self._pick(item["fertilizer"], lang),
            }
            if not q or q in " ".join(entry.values()).lower():
                result.append(entry)
        return result

    def get_soil_guides(self, lang: str = "en") -> List[Dict[str, str]]:
        return [
            {
                "id": item["id"],
                "title": self._pick(item["title"], lang),
                "details": self._pick(item["details"], lang),
            }
            for item in self.soil_guides
        ]

    def get_diseases(self, lang: str = "en", query: str = "") -> List[Dict[str, str]]:
        q = query.strip().lower()
        result = []
        for item in self.diseases:
            entry = {
                "id": item["id"],
                "crop": item.get("crop", ""),
                "name": self._pick(item["name"], lang),
                "name_en": self._pick(item["name"], "en"),
                "symptoms": self._pick(item["symptoms"], lang),
                "prevention": self._pick(item["prevention"], lang),
                "expert_note": self._pick(item["expert_note"], lang),
            }
            if not q or q in " ".join(entry.values()).lower():
                result.append(entry)
        return result

    def get_schemes(self, lang: str = "en", query: str = "") -> List[Dict[str, str]]:
        q = query.strip().lower()
        result = []
        for item in self.schemes:
            entry = {
                "id": item["id"],
                "name": self._pick(item["name"], lang),
                "portal": item.get("portal", ""),
                "benefit": self._pick(item["benefit"], lang),
                "eligibility": self._pick(item["eligibility"], lang),
                "how_to_apply": self._pick(item["how_to_apply"], lang),
            }
            if not q or q in " ".join(entry.values()).lower():
                result.append(entry)
        return result
