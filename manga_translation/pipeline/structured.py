"""
Structured pipeline: conditioned translation using voice profiles + decision ledger.
This is what beats the baseline.
"""
import anthropic
import json
import uuid
import snowflake.connector
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ANTHROPIC_API_KEY, SNOWFLAKE_CONFIG, SERIES_ID
from profiles.character_store import get_profile_by_name
from profiles.archetypes import get_archetype

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def build_voice_prompt(speaker_profile: dict, addressee_profile: dict | None, jp_text: str) -> str:
    """
    Build the conditioned prompt from profiles.
    The cascade: archetype base → character delta → relationship modifier.
    """
    speaker_name = speaker_profile.get("name_en", "Unknown") if speaker_profile else "Unknown"
    addressee_name = addressee_profile.get("name_en", "Unknown") if addressee_profile else "Unknown"

    speaker_voice = ""
    if speaker_profile:
        archetype = get_archetype(speaker_profile.get("archetype_id", "shonen_hero"))
        speech_tics = speaker_profile.get("speech_tics") or {}
        if isinstance(speech_tics, str):
            try:
                speech_tics = json.loads(speech_tics)
            except Exception:
                speech_tics = {}

        speaker_voice = f"""
SPEAKER: {speaker_name}
  Archetype: {archetype.get('name', '')}
  Register: {speaker_profile.get('register_base', 'casual')}
  Dialect: {speaker_profile.get('dialect', 'standard')}
  Pronoun (JP): {speaker_profile.get('pronoun_jp', '')}
  English voice guide: {archetype.get('english_voice', '')}
  Speech tics: {json.dumps(speech_tics, ensure_ascii=False)}
"""

    addressee_voice = ""
    if addressee_profile:
        addressee_voice = f"\nADDRESSEE: {addressee_name} (adjust formality/address based on their relationship)"

    return f"""You are a performance-preserving manga translator. Your job is not just to translate words — it is to preserve the VOICE of each character, including their register, dialect, and social stance.

{speaker_voice}{addressee_voice}

RULES:
1. Preserve register exactly — if speaker is formal, translation must be formal
2. Preserve deliberate register SHIFTS — they are character choices, not errors
3. Preserve speech tics and signature patterns listed above
4. If dialect markers exist in Japanese (Kansai: やん/ねん/で, archaic: じゃ/わし), reflect them through vocabulary and rhythm in English
5. Do NOT flatten honorifics — find English structural equivalents
6. Output ONLY the translated line. No notes.

Japanese: {jp_text}
"""


def get_decision_ledger(series_id: str) -> dict:
    """Fetch all canonical term decisions for this series."""
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        SELECT jp_term, en_canonical FROM DECISIONS WHERE series_id = %s
    """, (series_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {r[0]: r[1] for r in rows}


def translate_structured(jp_text: str, speaker_name: str, addressee_name: str) -> tuple[str, float]:
    """Conditioned translation with voice profiles."""
    speaker  = get_profile_by_name(speaker_name)
    addressee = get_profile_by_name(addressee_name) if addressee_name != "unknown" else None

    prompt = build_voice_prompt(speaker, addressee, jp_text)

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}]
    )
    translation = message.content[0].text.strip()
    confidence = 0.8 if speaker else 0.4
    return translation, confidence


def update_segment_structured(segment_id: str, structured_output: str, confidence: float):
    """Write the structured translation back to the segment row."""
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        UPDATE SEGMENTS
        SET structured_output = %s, confidence_score = %s
        WHERE segment_id = %s
    """, (structured_output, confidence, segment_id))
    conn.commit()
    cur.close()
    conn.close()


def run_structured_on_chapter(chapter_number: int):
    """
    Pull all segments for a chapter that have baseline but no structured output yet.
    Run conditioned translation on each.
    """
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        SELECT segment_id, jp_source, speaker_id, addressee_id
        FROM SEGMENTS
        WHERE series_id = %s
          AND chapter_number = %s
          AND jp_source IS NOT NULL
          AND structured_output IS NULL
        ORDER BY segment_index
    """, (SERIES_ID, chapter_number))
    rows = cur.fetchall()
    cur.close()
    conn.close()

    print(f"Chapter {chapter_number}: running structured translation on {len(rows)} segments...")
    for segment_id, jp_source, speaker_id, addressee_id in rows:
        speaker_name  = speaker_id  or "unknown"
        addressee_name = addressee_id or "unknown"
        translation, confidence = translate_structured(jp_source, speaker_name, addressee_name)
        update_segment_structured(segment_id, translation, confidence)

    print(f"Chapter {chapter_number}: structured translation complete.")


if __name__ == "__main__":
    # Smoke test
    jp = "なるほどね。科学的に考えれば、絶対に解決できる。10,000,000,000%確実だ。"
    result, conf = translate_structured(jp, "senku", "chrome")
    print(f"Structured: {result}")
    print(f"Confidence: {conf}")
