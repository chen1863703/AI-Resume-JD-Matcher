def build_match_prompt(resume_text: str, jd_text: str) -> str:
    return f"""
你是一个技术招聘简历分析助手。请根据【简历内容】和【岗位JD】分析匹配度。

要求：
1. 必须返回 JSON 格式。
2. 不要输出 Markdown。
3. 不要输出代码块。
4. 分数范围为 0-100。
5. 分析要具体，不要泛泛而谈。
6. missing_skills 必须列出岗位需要但简历没有明显体现的能力。
7. suggestions 要给出可执行的简历优化建议。
8. interview_questions 要根据简历和岗位生成可能的面试问题。

请严格按照下面格式返回：

{{
  "overall_score": 0,
  "skill_score": 0,
  "project_score": 0,
  "education_score": 0,
  "experience_score": 0,
  "matched_skills": [],
  "missing_skills": [],
  "risk_points": [],
  "suggestions": [],
  "interview_questions": []
}}

【简历内容】
{resume_text}

【岗位JD】
{jd_text}
"""