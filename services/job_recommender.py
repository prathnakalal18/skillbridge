"""AI-based career role recommendation engine using real skill matching."""

from services.skill_matcher import match_skills


def recommend_job_roles(resume_skills: list[str], job_roles, resource_lookup: dict | None = None) -> list[dict]:
    """
    Evaluate a user's resume skills against every predefined active JobRole.
    Returns roles sorted by compatibility_score descending.
    Note: These are recommended career roles based on skill requirements, NOT live vacancies.
    """
    recommendations = []

    for role in job_roles:
        req_items = [
            {
                "skill_name": sk.skill_name,
                "category": sk.category,
                "importance": sk.importance,
            }
            for sk in role.required_skills.all()
        ]
        if not req_items:
            continue

        result = match_skills(resume_skills, req_items, resource_lookup=resource_lookup)

        priority_order = {"High": 0, "Medium": 1, "Low": 2}
        skills_to_improve = sorted(
            result["missing_skills"] + result["partial_matches"],
            key=lambda x: (priority_order.get(x["priority"], 3), x["required_skill"]),
        )

        # Build concise ordered learning path for top 4 gaps
        learning_path = [
            {
                "skill": item["required_skill"],
                "priority": item["priority"],
                "status": item["match_status"],
                "resource_title": item["recommended_resource_title"],
                "resource_url": item["recommended_resource_url"],
            }
            for item in skills_to_improve[:4]
        ]

        recommendations.append(
            {
                "role_id": role.id,
                "title": role.title,
                "category": role.category,
                "experience_level": role.experience_level,
                "description": role.description,
                "compatibility_score": result["compatibility_score"],
                "matched_skills": [m["required_skill"] for m in result["exact_matches"]],
                "partial_skills": [m["required_skill"] for m in result["partial_matches"]],
                "missing_skills": [m["required_skill"] for m in result["missing_skills"]],
                "skills_to_improve": skills_to_improve,
                "learning_path": learning_path,
                "engine_used": result["engine_used"],
            }
        )

    recommendations.sort(key=lambda r: (r["compatibility_score"], len(r["matched_skills"])), reverse=True)
    return recommendations
