import os
import json
from pathlib import Path

import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH, override=True)


def clean_json_text(text: str) -> str:
    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "", 1).strip()

    if text.startswith("```"):
        text = text.replace("```", "", 1).strip()

    if text.endswith("```"):
        text = text[:-3].strip()

    return text


def call_llm(prompt: str) -> dict:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    api_url = os.getenv("DEEPSEEK_API_URL")
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

    if api_key:
        api_key = api_key.strip()

    if api_url:
        api_url = api_url.strip()

    if model:
        model = model.strip()

    if not api_key:
        raise ValueError(f"没有配置 DEEPSEEK_API_KEY，请检查 .env 文件：{ENV_PATH}")

    if not api_url:
        raise ValueError(f"没有配置 DEEPSEEK_API_URL，请检查 .env 文件：{ENV_PATH}")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "你是一个严格返回 JSON 的技术招聘简历分析助手。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.2,
        "stream": False
    }

    response = requests.post(
        api_url,
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"]

    cleaned_content = clean_json_text(content)

    try:
        return json.loads(cleaned_content)
    except json.JSONDecodeError:
        return {
            "overall_score": 0,
            "skill_score": 0,
            "project_score": 0,
            "education_score": 0,
            "experience_score": 0,
            "matched_skills": [],
            "missing_skills": [],
            "risk_points": ["模型返回内容不是合法 JSON"],
            "suggestions": ["请检查 Prompt 或模型返回格式"],
            "interview_questions": [],
            "raw_content": content
        }