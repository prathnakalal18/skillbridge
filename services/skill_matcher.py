"""
AI-Based Skill Matching Engine.

Calculates deterministic, explainable job compatibility scores using:
1. Exact canonical & alias matching.
2. Semantic similarity via optional Sentence Transformers (all-MiniLM-L6-v2)
   when installed, OR Scikit-learn TF-IDF (word + char n-gram) cosine similarity.
3. Curated skill-ontology relation matching for closely related technologies.

NEVER generates random scores. Always reports which engine ran and the exact math.
"""

import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from services.skill_catalog import SKILL_DEFINITIONS

IMPORTANCE_WEIGHTS = {
    "High": 3.0,
    "Medium": 2.0,
    "Low": 1.0,
}

# Lazy cache for optional SentenceTransformer model
_ST_MODEL = None
_ST_CHECKED = False


def _try_load_sentence_transformer():
    """Attempt to load Sentence Transformers only when enabled and installed."""
    global _ST_MODEL, _ST_CHECKED
    if _ST_CHECKED:
        return _ST_MODEL
    _ST_CHECKED = True

    mode = os.environ.get("USE_SENTENCE_TRANSFORMERS", "auto").lower()
    if mode == "false":
        return None

    try:
        from sentence_transformers import SentenceTransformer

        model_name = os.environ.get("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2")
        _ST_MODEL = SentenceTransformer(model_name)
    except Exception:
        _ST_MODEL = None
    return _ST_MODEL


def _normalize(skill: str) -> str:
    return re.sub(r"\s+", " ", (skill or "").strip().lower())


def _build_alias_lookup():
    lookup = {}
    for canonical, meta in SKILL_DEFINITIONS.items():
        lookup[_normalize(canonical)] = canonical
        for alias in meta.get("aliases", []):
            lookup[_normalize(alias)] = canonical
    return lookup


ALIAS_LOOKUP = _build_alias_lookup()


def _canonicalize(skill: str) -> str:
    norm = _normalize(skill)
    return ALIAS_LOOKUP.get(norm, skill.strip())


def _enrich_skill_text(skill: str) -> str:
    """Expand a skill name with its category, description, and aliases for TF-IDF/embedding."""
    canon = _canonicalize(skill)
    meta = SKILL_DEFINITIONS.get(canon)
    if not meta:
        return canon.lower()
    parts = [
        canon,
        meta.get("category", ""),
        meta.get("description", ""),
        " ".join(meta.get("aliases", [])),
    ]
    return " ".join(parts).lower()


def _are_ontology_related(req_canon: str, res_canon: str) -> bool:
    """Return True if two distinct skills are explicitly related in the skill graph."""
    req_meta = SKILL_DEFINITIONS.get(req_canon, {})
    res_meta = SKILL_DEFINITIONS.get(res_canon, {})
    if res_canon in req_meta.get("related", []):
        return True
    if req_canon in res_meta.get("related", []):
        return True
    return False


def _compute_similarity_matrix(req_skills: list[str], res_skills: list[str]):
    """
    Compute pairwise cosine similarity between required skills and resume skills.
    Returns (matrix, engine_name).
    """
    if not req_skills or not res_skills:
        return [], "Exact & Ontology Matcher (empty comparison set)"

    req_texts = [_enrich_skill_text(s) for s in req_skills]
    res_texts = [_enrich_skill_text(s) for s in res_skills]

    # Option 1: Sentence Transformers (if installed and loaded)
    st_model = _try_load_sentence_transformer()
    if st_model is not None:
        req_emb = st_model.encode(req_texts, normalize_embeddings=True)
        res_emb = st_model.encode(res_texts, normalize_embeddings=True)
        sim = req_emb @ res_emb.T
        model_name = os.environ.get("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2")
        return sim, f"Sentence Transformers ({model_name}) + Skill Ontology"

    # Option 2: Scikit-learn TF-IDF (word + character n-grams) semantic similarity
    corpus = req_texts + res_texts
    word_vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))

    word_matrix = word_vec.fit_transform(corpus)
    char_matrix = char_vec.fit_transform(corpus)

    n_req = len(req_texts)
    word_sim = cosine_similarity(word_matrix[:n_req], word_matrix[n_req:])
    char_sim = cosine_similarity(char_matrix[:n_req], char_matrix[n_req:])
    blended = 0.65 * word_sim + 0.35 * char_sim

    return blended, "TF-IDF Cosine Similarity (scikit-learn) + Skill Ontology"


def match_skills(
    resume_skills: list[str],
    required_skills: list[dict],
    resource_lookup: dict | None = None,
) -> dict:
    """
    Compare extracted resume skills against required job skills.

    Parameters:
        resume_skills: list of skill name strings from the user's resume.
        required_skills: list of dicts with keys:
            skill_name, category (optional), importance ('High'/'Medium'/'Low').
        resource_lookup: optional dict mapping lowercase skill_name -> LearningResource obj/dict.

    Returns dict containing:
        compatibility_score, total_required, matched_count, partial_count, missing_count,
        exact_matches, partial_matches, missing_skills, all_results, engine_used, score_explanation
    """
    resource_lookup = resource_lookup or {}

    # Deduplicate resume skills while preserving display casing
    res_unique = []
    res_canon_map = {}
    for raw in resume_skills:
        clean = (raw or "").strip()
        if not clean:
            continue
        canon = _canonicalize(clean)
        if canon.lower() not in res_canon_map:
            res_canon_map[canon.lower()] = clean
            res_unique.append(canon)

    # Deduplicate required skills
    req_unique = []
    seen_req = set()
    for item in required_skills:
        raw_name = item.get("skill_name", "").strip()
        if not raw_name:
            continue
        canon = _canonicalize(raw_name)
        if canon.lower() in seen_req:
            continue
        seen_req.add(canon.lower())
        importance = item.get("importance", "Medium")
        if importance not in IMPORTANCE_WEIGHTS:
            importance = "Medium"
        category = item.get("category") or SKILL_DEFINITIONS.get(canon, {}).get(
            "category", "Technical Skills"
        )
        req_unique.append(
            {
                "skill_name": canon,
                "category": category,
                "importance": importance,
                "weight": IMPORTANCE_WEIGHTS[importance],
            }
        )

    if not req_unique:
        return {
            "compatibility_score": 0.0,
            "total_required": 0,
            "matched_count": 0,
            "partial_count": 0,
            "missing_count": 0,
            "exact_matches": [],
            "partial_matches": [],
            "missing_skills": [],
            "all_results": [],
            "engine_used": "No required skills provided",
            "score_explanation": "Add or extract at least one required skill to calculate a compatibility score.",
        }

    req_names = [r["skill_name"] for r in req_unique]
    sim_matrix, engine_used = _compute_similarity_matrix(req_names, res_unique)

    all_results = []
    exact_matches = []
    partial_matches = []
    missing_skills = []

    total_weight = 0.0
    earned_weight = 0.0

    for i, req in enumerate(req_unique):
        req_name = req["skill_name"]
        weight = req["weight"]
        total_weight += weight

        res_info = resource_lookup.get(req_name.lower())
        rec_title = ""
        rec_url = ""
        if res_info:
            if isinstance(res_info, dict):
                rec_title = res_info.get("title", "")
                rec_url = res_info.get("url", "")
            else:
                rec_title = res_info.title
                rec_url = res_info.url

        # 1. Exact canonical/alias match
        if req_name.lower() in res_canon_map:
            matched_display = res_canon_map[req_name.lower()]
            earned_weight += weight * 1.0
            row = {
                "required_skill": req_name,
                "category": req["category"],
                "importance": req["importance"],
                "weight": weight,
                "match_status": "exact",
                "matched_resume_skill": matched_display,
                "similarity_score": 1.0,
                "reason": "Direct match or canonical alias found in your resume.",
                "priority": "Low",
                "recommended_resource_title": rec_title,
                "recommended_resource_url": rec_url,
            }
            exact_matches.append(row)
            all_results.append(row)
            continue

        # 2. Check best semantic/ontology match
        best_sim = 0.0
        best_res_skill = ""
        best_is_ontology = False

        if res_unique:
            for j, res_name in enumerate(res_unique):
                raw_sim = float(sim_matrix[i][j]) if len(sim_matrix) > 0 else 0.0
                ontology_hit = _are_ontology_related(req_name, res_name)
                # Combine cosine similarity with curated ontology boost only when genuinely related
                effective_sim = max(raw_sim, 0.58) if ontology_hit else raw_sim
                if effective_sim > best_sim:
                    best_sim = effective_sim
                    best_res_skill = res_canon_map[res_name.lower()]
                    best_is_ontology = ontology_hit

        if best_sim >= 0.48 and best_res_skill:
            credit = 0.5
            earned_weight += weight * credit
            reason = (
                f"Related skill '{best_res_skill}' detected via skill ontology (similarity {best_sim:.0%})."
                if best_is_ontology
                else f"Semantic similarity match with '{best_res_skill}' ({best_sim:.0%})."
            )
            priority = "Medium" if req["importance"] == "High" else "Low"
            row = {
                "required_skill": req_name,
                "category": req["category"],
                "importance": req["importance"],
                "weight": weight,
                "match_status": "partial",
                "matched_resume_skill": best_res_skill,
                "similarity_score": round(min(best_sim, 0.99), 3),
                "reason": reason,
                "priority": priority,
                "recommended_resource_title": rec_title,
                "recommended_resource_url": rec_url,
            }
            partial_matches.append(row)
            all_results.append(row)
        else:
            row = {
                "required_skill": req_name,
                "category": req["category"],
                "importance": req["importance"],
                "weight": weight,
                "match_status": "missing",
                "matched_resume_skill": "",
                "similarity_score": round(best_sim, 3),
                "reason": "Not detected in your resume skills or closely related technologies.",
                "priority": req["importance"],  # High/Medium/Low matches importance directly
                "recommended_resource_title": rec_title,
                "recommended_resource_url": rec_url,
            }
            missing_skills.append(row)
            all_results.append(row)

    score = round((earned_weight / total_weight) * 100, 1) if total_weight > 0 else 0.0

    # Clear, honest mathematical explanation
    explanation = (
        f"Score Formula: (Earned Weight / Total Required Weight) × 100. "
        f"Weights: High = 3, Medium = 2, Low = 1. "
        f"Credit: Exact Match = 100%, Partial/Related Match = 50%, Missing = 0%. "
        f"Calculation: ({earned_weight:.1f} / {total_weight:.1f}) × 100 = {score:.1f}% "
        f"across {len(exact_matches)} exact, {len(partial_matches)} partial, and "
        f"{len(missing_skills)} missing skills."
    )

    return {
        "compatibility_score": score,
        "total_required": len(req_unique),
        "matched_count": len(exact_matches),
        "partial_count": len(partial_matches),
        "missing_count": len(missing_skills),
        "exact_matches": exact_matches,
        "partial_matches": partial_matches,
        "missing_skills": missing_skills,
        "all_results": all_results,
        "engine_used": engine_used,
        "score_explanation": explanation,
    }
