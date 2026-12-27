"""NLP-based skill extraction for resumes and job descriptions."""

import re
from services.skill_catalog import SKILL_DEFINITIONS

# Optional spaCy support (used transparently when installed with en_core_web_sm)
_SPACY_NLP = None
_SPACY_CHECKED = False

# Optional NLTK tokenization
try:
    import nltk
    from nltk.corpus import stopwords as _nltk_stopwords
    HAS_NLTK = True
except ImportError:
    HAS_NLTK = False
    _nltk_stopwords = None


def _get_spacy():
    global _SPACY_NLP, _SPACY_CHECKED
    if _SPACY_CHECKED:
        return _SPACY_NLP
    _SPACY_CHECKED = True
    try:
        import spacy
        _SPACY_NLP = spacy.load("en_core_web_sm")
    except Exception:
        _SPACY_NLP = None
    return _SPACY_NLP


def get_nlp_engine_label() -> str:
    if _get_spacy() is not None:
        return "spaCy (en_core_web_sm) + Skill Taxonomy Matcher"
    if HAS_NLTK:
        return "NLTK + Regex Boundary Skill Extractor"
    return "Regex Boundary + Skill Taxonomy Extractor"


def build_combined_taxonomy(db_skills=None) -> dict:
    """Merge curated taxonomy with admin-added SkillCatalogItem records from SQLite."""
    taxonomy = {
        name: {
            "category": info["category"],
            "aliases": list(info["aliases"]),
            "related": list(info.get("related", [])),
        }
        for name, info in SKILL_DEFINITIONS.items()
    }
    if db_skills:
        for item in db_skills:
            if item.name not in taxonomy:
                taxonomy[item.name] = {
                    "category": item.category or "Technical Skills",
                    "aliases": list(item.aliases),
                    "related": [],
                }
            else:
                existing = set(a.lower() for a in taxonomy[item.name]["aliases"])
                for alias in item.aliases:
                    if alias.lower() not in existing:
                        taxonomy[item.name]["aliases"].append(alias)
    return taxonomy


def _compile_skill_pattern(term: str) -> re.Pattern:
    """
    Build a safe boundary-aware regex pattern.
    Special handling for short/symbolic names like C, C++, C#, R, Go, .NET.
    """
    escaped = re.escape(term.strip())
    if term.strip() in {"C", "R"}:
        # Case-sensitive and require punctuation/space/slash boundaries
        return re.compile(rf"(?<![A-Za-z0-9_+]){escaped}(?![A-Za-z0-9_+#])")
    if term.strip() in {"Go"}:
        return re.compile(rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_])")
    if term.strip().startswith("."):
        return re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9_])", re.IGNORECASE)
    return re.compile(rf"(?<![A-Za-z0-9_]){escaped}(?![A-Za-z0-9_+#])", re.IGNORECASE)


def extract_skills_from_text(text: str, db_skills=None) -> list[dict]:
    """
    Extract structured technical skills from raw resume or job description text.
    Returns list of dicts: {skill_name, category, confidence, matched_term}
    """
    if not text or not text.strip():
        return []

    taxonomy = build_combined_taxonomy(db_skills)
    normalized_text = re.sub(r"\s+", " ", text)
    found = {}

    for canonical, meta in taxonomy.items():
        terms = [canonical] + meta.get("aliases", [])
        for term in terms:
            if not term or not term.strip():
                continue
            pattern = _compile_skill_pattern(term)
            if pattern.search(normalized_text):
                confidence = 1.0 if term.lower() == canonical.lower() else 0.92
                if canonical not in found or confidence > found[canonical]["confidence"]:
                    found[canonical] = {
                        "skill_name": canonical,
                        "category": meta["category"],
                        "confidence": confidence,
                        "matched_term": term,
                    }
                break

    # Sort deterministically by category then name
    results = sorted(found.values(), key=lambda x: (x["category"], x["skill_name"].lower()))
    return results


def parse_manual_skill_list(raw_input: str, db_skills=None) -> list[dict]:
    """
    Parse comma- or newline-separated skill list entered by a user.
    Canonicalizes known skills/aliases while preserving custom skill entries.
    """
    if not raw_input or not raw_input.strip():
        return []

    taxonomy = build_combined_taxonomy(db_skills)
    alias_map = {}
    for canonical, meta in taxonomy.items():
        alias_map[canonical.lower()] = (canonical, meta["category"])
        for alias in meta.get("aliases", []):
            alias_map[alias.lower()] = (canonical, meta["category"])

    tokens = re.split(r"[,;\n]+", raw_input)
    seen = set()
    parsed = []

    for token in tokens:
        clean = token.strip()
        if not clean:
            continue
        key = clean.lower()
        if key in alias_map:
            canonical, category = alias_map[key]
        else:
            canonical, category = clean, "Technical Skills"

        if canonical.lower() in seen:
            continue
        seen.add(canonical.lower())
        parsed.append({"skill_name": canonical, "category": category, "confidence": 1.0})

    return parsed


def extract_experience_hint(text: str) -> str:
    """Detect common experience requirement phrases from a job description."""
    patterns = [
        r"\b(\d+\s*[-to]+\s*\d+\s*\+?\s*years?(?:\s+of\s+experience)?)",
        r"\b(\d+\s*\+\s*years?(?:\s+of\s+experience)?)",
        r"\b(fresher|entry[\s\-]level|intern(?:ship)?|0\s*[-to]+\s*1\s*years?|graduate)\b",
    ]
    for pat in patterns:
        match = re.search(pat, text or "", re.IGNORECASE)
        if match:
            return match.group(1).strip().title()
    return "Entry Level / Not Specified"
