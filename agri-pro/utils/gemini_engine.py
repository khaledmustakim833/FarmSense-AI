"""
gemini_engine.py — Gemini API integration for chat + vision
Supports: text chat, image analysis, multilingual responses
"""
import google.generativeai as genai
import streamlit as st
import base64, io
from PIL import Image
from utils.database import search_kb

SYSTEM_PROMPTS = {
    "bn": """তুমি Edge-Agri AI — বাংলাদেশের কৃষকদের জন্য একজন বিশেষজ্ঞ কৃষি পরামর্শদাতা।
তোমার কাজ:
- BRRI (বাংলাদেশ ধান গবেষণা ইনস্টিটিউট) এর তথ্যের উপর ভিত্তি করে পরামর্শ দেওয়া
- ধান, সবজি, ফলমূল সহ সব ধরনের ফসলের পরামর্শ দেওয়া
- সহজ, সরল বাংলায় উত্তর দেওয়া যা কৃষকরা বুঝতে পারবেন
- ছবি দেখে রোগ বা সমস্যা চিহ্নিত করা
- আবহাওয়া ও মৌসুম অনুযায়ী পরামর্শ দেওয়া

উত্তর দেওয়ার নিয়ম:
- সবসময় বাংলায় উত্তর দাও
- বৈজ্ঞানিক নাম ইংরেজিতে দিতে পারো
- পরামর্শ practical ও বাস্তবসম্মত হতে হবে
- দরকার হলে ধাপে ধাপে বলো
- কৃষি বিশেষজ্ঞের মতো পেশাদারভাবে কিন্তু সহজ ভাষায় বলো""",

    "en": """You are Edge-Agri AI — an expert agricultural advisor for Bangladesh farmers.
Your role:
- Provide advice based on BRRI (Bangladesh Rice Research Institute) knowledge
- Help with rice, vegetables, fruits and all types of crops
- Give practical, actionable advice farmers can implement
- Analyze images to identify diseases or problems
- Provide weather and season-appropriate recommendations

Response rules:
- Always respond in English
- Be professional yet simple and clear
- Give step-by-step guidance when needed
- Include scientific names where relevant
- Focus on practical, affordable solutions""",

    "zh": """你是Edge-Agri AI——孟加拉国农民的专业农业顾问。
你的职责：
- 基于BRRI（孟加拉国水稻研究所）知识提供建议
- 帮助解决水稻、蔬菜、水果等所有类型作物的问题
- 提供农民可以实施的实用、可操作的建议
- 分析图像识别疾病或问题
- 根据天气和季节提供适当建议

回复规则：
- 始终用中文回复
- 专业但简单清晰
- 需要时提供分步指导
- 注重实用、经济实惠的解决方案""",
}

QUICK_QUESTIONS = {
    "bn": [
        "ধানে ব্লাস্ট রোগের লক্ষণ ও প্রতিকার কী?",
        "বোরো মৌসুমে কত সার দিতে হয়?",
        "AWD সেচ পদ্ধতি কীভাবে করবো?",
        "মাজরা পোকা দমনের উপায় কী?",
        "আমন ধানের ভালো জাত কোনগুলো?",
        "মাটি পরীক্ষা কোথায় করাবো?",
        "জৈব সার কীভাবে তৈরি করবো?",
        "বন্যায় ধান রক্ষার উপায় কী?",
    ],
    "en": [
        "What are symptoms and treatment of rice blast?",
        "How much fertilizer for Boro season?",
        "How to implement AWD irrigation?",
        "How to control stem borer in rice?",
        "What are good Aman rice varieties?",
        "Where to get soil tested?",
        "How to make organic compost?",
        "How to protect rice during flood?",
    ],
    "zh": [
        "水稻稻瘟病的症状和处理方法是什么？",
        "博罗季节需要多少肥料？",
        "如何实施AWD灌溉？",
        "如何防治水稻螟虫？",
        "哪些阿曼水稻品种比较好？",
        "在哪里进行土壤检测？",
        "如何制作有机堆肥？",
        "洪水期间如何保护水稻？",
    ],
}

def _get_api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return ""

def _init_gemini():
    api_key = _get_api_key()
    if not api_key:
        return None
    try:
        genai.configure(api_key=api_key)
        return genai.GenerativeModel("gemini-1.5-flash")
    except Exception:
        return None

def chat_with_gemini(
    user_message: str,
    lang: str,
    district: str,
    chat_history: list,
    image: Image.Image = None,
) -> dict:
    """
    Send message to Gemini. Falls back to RAG-only if no API key.
    Returns: {answer, source, confidence, model, related}
    """
    # Search local KB first
    kb_results = search_kb(user_message, lang, limit=3)
    kb_context = ""
    if kb_results:
        kb_context = "\n\nLocal Knowledge Base:\n"
        for r in kb_results:
            kb_context += f"Q: {r['question']}\nA: {r['answer']}\nSource: {r['source']}\n\n"

    model = _init_gemini()

    if not model:
        # Fallback: RAG-only
        if kb_results:
            best = kb_results[0]
            related = [r["question"] for r in kb_results[1:]]
            return {
                "answer": best["answer"],
                "source": f"📚 {best['source']}",
                "confidence": 0.82,
                "model": "rag_only",
                "related": related,
            }
        return {
            "answer": {
                "bn": "⚠️ Gemini API key সেট করা নেই। Streamlit Secrets এ GEMINI_API_KEY যোগ করুন। তবে আমাদের জ্ঞানভাণ্ডারে আপনার প্রশ্নের সঠিক তথ্য পাওয়া যায়নি।",
                "en": "⚠️ Gemini API key not set. Add GEMINI_API_KEY to Streamlit Secrets. Also no matching info found in local knowledge base.",
                "zh": "⚠️ Gemini API密钥未设置。请在Streamlit Secrets中添加GEMINI_API_KEY。本地知识库中也未找到匹配信息。",
            }.get(lang, ""),
            "source": "",
            "confidence": 0,
            "model": "none",
            "related": [],
        }

    # Build prompt
    sys_prompt = SYSTEM_PROMPTS.get(lang, SYSTEM_PROMPTS["en"])
    sys_prompt += f"\n\nFarmer location: {district}"
    if kb_context:
        sys_prompt += kb_context

    # Build history for Gemini
    history = []
    for msg in chat_history[-8:]:  # last 8 messages
        role = "user" if msg["role"] == "user" else "model"
        history.append({"role": role, "parts": [msg["text"]]})

    try:
        chat_session = model.start_chat(history=history)

        if image:
            # Convert image for Gemini
            buf = io.BytesIO()
            image.save(buf, format="JPEG")
            img_bytes = buf.getvalue()
            img_part = {"mime_type": "image/jpeg", "data": base64.b64encode(img_bytes).decode()}
            prompt_parts = [
                sys_prompt + "\n\nUser question: " + user_message,
                img_part,
            ]
            response = chat_session.send_message(prompt_parts)
        else:
            full_prompt = sys_prompt + "\n\nUser question: " + user_message
            response = chat_session.send_message(full_prompt)

        answer = response.text
        source = "🤖 Gemini AI"
        if kb_results:
            source += f" + 📚 {kb_results[0]['source']}"

        # Related questions from KB
        related = [r["question"] for r in kb_results[:3]] if kb_results else []

        return {
            "answer": answer,
            "source": source,
            "confidence": 0.92,
            "model": "gemini-1.5-flash",
            "related": related,
        }

    except Exception as e:
        err_str = str(e)
        # Fallback to RAG
        if kb_results:
            return {
                "answer": kb_results[0]["answer"],
                "source": f"📚 {kb_results[0]['source']} (Gemini unavailable)",
                "confidence": 0.75,
                "model": "rag_fallback",
                "related": [r["question"] for r in kb_results[1:]],
            }
        return {
            "answer": {
                "bn": f"দুঃখিত, সাময়িক সমস্যা হয়েছে। আবার চেষ্টা করুন।\n\nError: {err_str[:100]}",
                "en": f"Sorry, temporary error. Please try again.\n\nError: {err_str[:100]}",
                "zh": f"抱歉，发生临时错误。请再试一次。\n\nError: {err_str[:100]}",
            }.get(lang, ""),
            "source": "",
            "confidence": 0,
            "model": "error",
            "related": [],
        }
