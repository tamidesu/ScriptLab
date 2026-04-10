"""
ScriptLab Smart Features
=========================
Domain-specific AI features for screenplay writing.
Analyzes story logic, pacing, character arcs, and continuity.
All features are ambient-safe (never block saves) or explicitly on-demand.
"""

import logging
import json
from datetime import date
from typing import Optional

from ai.groq_client import GroqClient

logger = logging.getLogger(__name__)
GROQ = GroqClient()


def analyze_story_logic(screenplay) -> dict:
    """
    On-demand story logic validator.
    Checks for continuity issues, unresolved subplots, character contradictions,
    timeline errors, and narrative gaps between scenes.

    Intended for: full screenplay review before revision passes.
    """
    from screenplay.models import Scene, Character

    try:
        scenes = Scene.objects.filter(screenplay=screenplay).order_by("act", "scene_number")
        characters = Character.objects.filter(screenplay=screenplay)

        # Build compact story outline
        scene_outline = "\n".join([
            f"Scene {s.scene_number} (Act {s.act}) - {s.heading}: {s.synopsis or s.content[:100]}"
            for s in scenes[:30]
        ])

        char_list = "\n".join([
            f"- {c.name} ({c.role_type}): {c.arc_summary[:100] if c.arc_summary else 'No arc defined'}"
            for c in characters
        ])

        messages = [
            {
                "role": "system",
                "content": (
                    f"You are a senior story editor for ScriptLab. "
                    f"You analyze screenplays for structural integrity. "
                    f"Today: {date.today().isoformat()}. Return ONLY valid JSON."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Think step by step, then produce the JSON.\n\n"
                    f"SCREENPLAY: \"{screenplay.title}\" ({screenplay.genre}, {screenplay.act_structure})\n"
                    f"LOGLINE: {screenplay.logline}\n\n"
                    f"CHARACTERS:\n{char_list}\n\n"
                    f"SCENE OUTLINE:\n{scene_outline}\n\n"
                    f"Identify story logic issues. Check for:\n"
                    f"1. Unresolved subplots\n2. Character arc contradictions\n"
                    f"3. Scene sequencing problems\n4. Missing setup/payoff pairs\n"
                    f"5. Act structure compliance\n\n"
                    f"Return JSON:\n"
                    f"{{\n"
                    f"  \"story_health_score\": 0.0,\n"
                    f"  \"issues\": [\n"
                    f"    {{\"type\": \"\", \"description\": \"\", \"scene_numbers\": [], \"severity\": \"low|medium|high\"}}\n"
                    f"  ],\n"
                    f"  \"strengths\": [\"strength1\"],\n"
                    f"  \"next_priority\": \"single most important fix\"\n"
                    f"}}"
                )
            }
        ]

        result = GROQ.call_json(messages, temperature=0.4)

        if result["success"]:
            analysis = result["parsed"]
            # Store in screenplay.ai_metadata
            meta = screenplay.ai_metadata or {}
            meta["story_logic"] = analysis
            screenplay.__class__.objects.filter(pk=screenplay.pk).update(ai_metadata=meta)
            return {"success": True, "analysis": analysis}
        else:
            return {"success": False, "error": "Analysis could not be completed"}

    except Exception as e:
        logger.error(f"Story logic analysis failed: {e}")
        return {"success": False, "error": str(e)}


def analyze_act_pacing(screenplay, act_number: int) -> dict:
    """
    On-demand pacing analyzer for a single act.
    Scores each scene for tempo, identifies static sequences,
    and suggests reordering or cutting.
    """
    from screenplay.models import Scene

    try:
        scenes = Scene.objects.filter(
            screenplay=screenplay, act=act_number
        ).order_by("scene_number")

        if not scenes.exists():
            return {"success": False, "error": f"No scenes found in Act {act_number}"}

        scene_data = "\n".join([
            f"Scene {s.scene_number}: {s.heading} | type: {s.scene_type} | pages: {s.page_estimate} | synopsis: {s.synopsis[:80] if s.synopsis else 'N/A'}"
            for s in scenes
        ])

        messages = [
            {
                "role": "system",
                "content": "You are a pacing specialist for ScriptLab. Return ONLY valid JSON."
            },
            {
                "role": "user",
                "content": (
                    f"SCREENPLAY: \"{screenplay.title}\" | ACT {act_number}\n"
                    f"ACT STRUCTURE: {screenplay.act_structure}\n\n"
                    f"SCENES:\n{scene_data}\n\n"
                    f"Analyze the pacing of Act {act_number}. Score each scene for momentum. "
                    f"Identify if the act has too many static dialogue scenes, "
                    f"missing action beats, or a momentum collapse.\n\n"
                    f"Return JSON:\n"
                    f"{{\n"
                    f"  \"act_pacing_score\": 0.0,\n"
                    f"  \"scene_scores\": [\n"
                    f"    {{\"scene_number\": 0, \"tempo\": \"static|building|peak|release\", \"score\": 0.0}}\n"
                    f"  ],\n"
                    f"  \"pacing_issues\": [\"issue description\"],\n"
                    f"  \"recommendations\": [\n"
                    f"    {{\"action\": \"reorder|cut|expand\", \"scene_number\": 0, \"reason\": \"\"}}\n"
                    f"  ]\n"
                    f"}}"
                )
            }
        ]

        result = GROQ.call_json(messages, temperature=0.4)

        if result["success"]:
            return {"success": True, "act": act_number, "analysis": result["parsed"]}
        return {"success": False, "error": "Pacing analysis could not be completed"}

    except Exception as e:
        logger.error(f"Pacing analysis failed: {e}")
        return {"success": False, "error": str(e)}


def generate_dialogue_alternatives(character, original_line: str, scene_context: str) -> dict:
    """
    Generates 3 alternative dialogue lines in the character's established voice.
    Core feature — called when user selects a line and clicks "Suggest Alternatives".
    """
    try:
        voice = character.voice_description or "No explicit voice description"
        ai_profile = character.ai_summary or ""

        # Expand voice reference from ai_metadata if available
        ai_meta = character.ai_metadata or {}
        voice_reference_parts = []
        if voice:
            voice_reference_parts.append(f"Writer's description: {voice[:200]}")
        if ai_profile:
            voice_reference_parts.append(f"AI analysis: {ai_profile[:200]}")
        if ai_meta.get("vocabulary_level"):
            voice_reference_parts.append(f"Vocabulary: {ai_meta['vocabulary_level']}")
        if ai_meta.get("sentence_style"):
            voice_reference_parts.append(f"Sentence style: {ai_meta['sentence_style']}")
        if ai_meta.get("emotional_register"):
            voice_reference_parts.append(f"Emotional register: {ai_meta['emotional_register']}")
        if ai_meta.get("avoid_words"):
            voice_reference_parts.append(f"Avoid: {', '.join(ai_meta['avoid_words'][:5])}")
        voice_reference = "\n".join(voice_reference_parts) if voice_reference_parts else "No profile yet."

        messages = [
            {
                "role": "system",
                "content": (
                    f"You are a dialogue specialist for ScriptLab. "
                    f"Your task is to rewrite a dialogue line so it better fits a character's "
                    f"specific voice profile.\n\n"
                    f"RULES:\n"
                    f"1. Every alternative must be derivable from the character's OWN voice profile "
                    f"provided in the user message. Do not apply general dramatic writing preferences.\n"
                    f"2. Match the vocabulary level, sentence style, and emotional register "
                    f"described in the profile — do not change those qualities in your rewrites.\n"
                    f"3. The goal is a line the same character would plausibly say. "
                    f"If the profile says terse, write terse. If verbose, write verbose. "
                    f"Do not impose a style the profile does not specify.\n"
                    f"4. Return ONLY valid JSON. No prose, no markdown fences."
                )
            },
            {
                "role": "user",
                "content": (
                    f"CHARACTER: {character.name} ({character.role_type})\n\n"
                    f"VOICE PROFILE:\n{voice_reference}\n\n"
                    f"SCENE CONTEXT:\n{scene_context[:300]}\n\n"
                    f"ORIGINAL LINE:\n\"{original_line}\"\n\n"
                    f"Generate 3 alternative lines that express the same meaning as the original "
                    f"but align more precisely with the voice profile above. "
                    f"Each alternative must match the vocabulary level, sentence style, and "
                    f"emotional register described in the profile.\n\n"
                    f"Return this exact JSON structure (no placeholders):\n"
                    f"{{\n"
                    f"  \"original\": \"<the original line>\",\n"
                    f"  \"alternatives\": [\n"
                    f"    {{\"text\": \"<the rewritten line>\", "
                    f"\"style\": \"<minimal | character | subtext>\", "
                    f"\"note\": \"<which profile trait this rewrite honors>\"}}\n"
                    f"  ]\n"
                    f"}}"
                )
            }
        ]

        result = GROQ.call_json(messages, temperature=0.5)

        if result["success"]:
            return {"success": True, "character": character.name, "suggestions": result["parsed"]}
        return {
            "success": False,
            "error": "Could not generate alternatives",
            "suggestions": {"original": original_line, "alternatives": []},
        }

    except Exception as e:
        logger.error(f"Dialogue alternatives failed: {e}")
        return {"success": False, "error": str(e)}


def build_character_voice_profile(character) -> dict:
    """
    Ambient feature — builds a detailed voice fingerprint for a character.
    Analyzes all their scenes and extracts vocabulary patterns, sentence structures,
    emotional registers. Stored in character.ai_metadata.

    Called on character save when voice_description or backstory changes.
    """
    try:
        from screenplay.models import Scene

        scenes = Scene.objects.filter(
            characters_in_scene=character
        ).order_by("-updated_at")[:10]

        dialogue_samples = []
        for scene in scenes:
            lines = scene.content.split("\n")
            in_dialogue = False
            for line in lines:
                if character.name.upper() in line:
                    in_dialogue = True
                    continue
                if in_dialogue and line.strip() and not line.strip().isupper():
                    dialogue_samples.append(line.strip())
                    in_dialogue = False

        profile_text = character.voice_description or ""
        backstory = character.backstory or ""
        motivation = character.motivation or ""
        sample_text = "\n".join(dialogue_samples[:20])

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a character voice analyst for ScriptLab. "
                    "Build detailed voice profiles to help writers maintain character consistency. "
                    "Return ONLY valid JSON."
                )
            },
            {
                "role": "user",
                "content": (
                    f"CHARACTER: {character.name} ({character.role_type})\n"
                    f"BACKSTORY: {backstory[:200]}\n"
                    f"MOTIVATION: {motivation[:150]}\n"
                    f"VOICE DESCRIPTION: {profile_text[:200]}\n"
                    f"SAMPLE DIALOGUE:\n{sample_text[:500] if sample_text else 'No scenes written yet'}\n\n"
                    f"Build a voice fingerprint for {character.name}. "
                    f"Identify vocabulary level, sentence length, use of subtext, emotional register, "
                    f"speech patterns, and key verbal tics or habits.\n\n"
                    f"Return this exact JSON structure (fill all fields with real values, "
                    f"not placeholders):\n"
                    f"{{\n"
                    f"  \"voice_summary\": \"<2-3 sentence description of how this character speaks>\",\n"
                    f"  \"vocabulary_level\": \"<one of: formal | educated | colloquial | dialect>\",\n"
                    f"  \"sentence_style\": \"<one of: terse | flowing | fragmented | verbose>\",\n"
                    f"  \"emotional_register\": \"<description of emotional tone, e.g. 'dry and detached'>\",\n"
                    f"  \"verbal_tics\": [\"<real tic or speech habit>\"],\n"
                    f"  \"avoid_words\": [\"<word or phrase inconsistent with their voice>\"],\n"
                    f"  \"sample_lines\": [\"<example line that sounds like this character>\", \"<another example>\"]\n"
                    f"}}"
                )
            }
        ]

        result = GROQ.call_json(messages, temperature=0.4)

        if result["success"]:
            profile = result["parsed"]
            # Update character
            character.__class__.objects.filter(pk=character.pk).update(
                ai_summary=profile.get("voice_summary", ""),
                ai_metadata=profile,
            )
            return {"success": True, "profile": profile}

        return {"success": False, "error": "Voice profile generation failed"}

    except Exception as e:
        logger.warning(f"Character voice profile failed for {character.pk}: {e}")
        return {"success": False, "error": str(e)}
