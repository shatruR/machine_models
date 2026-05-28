import anthropic
import uuid
import json
import snowflake.connector
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ANTHROPIC_API_KEY, SNOWFLAKE_CONFIG, SERIES_ID

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

BASELINE_PROMPT = """You are a manga translator. Translate the following Japanese dialogue to English.
Output only the translation. No notes, no explanations.

Japanese: {jp_text}
"""

def translate_baseline(jp_text: str) -> tuple[str, float]:
    """Zero-shot translation. No character context. This is the competitor baseline."""
    message = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=512,
        messages=[{"role": "user", "content": BASELINE_PROMPT.format(jp_text=jp_text)}]
    )
    translation = message.content[0].text.strip()
    # Haiku doesn't return logprobs — use output length ratio as a rough proxy
    confidence = min(1.0, len(translation) / max(len(jp_text), 1))
    return translation, confidence


def process_chapter(chapter_number: int, segments: list[dict], official_en: list[str] = None):
    """
    segments: list of {"jp": "...", "speaker": "...", "addressee": "..."}
    official_en: parallel list of official English translations if available
    """
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()

    chapter_id = f"{SERIES_ID}_ch{chapter_number:04d}"
    cur.execute("""
        INSERT INTO CHAPTERS (chapter_id, series_id, chapter_number, total_segments)
        SELECT %s, %s, %s, %s
        WHERE NOT EXISTS (SELECT 1 FROM CHAPTERS WHERE chapter_id = %s)
    """, (chapter_id, SERIES_ID, chapter_number, len(segments), chapter_id))

    inserted = 0
    for i, seg in enumerate(segments):
        jp_text     = seg.get("jp", "")
        speaker     = seg.get("speaker", "unknown")
        addressee   = seg.get("addressee", "unknown")
        official    = official_en[i] if official_en and i < len(official_en) else None

        baseline_translation, confidence = translate_baseline(jp_text)

        segment_id = str(uuid.uuid4())
        cur.execute("""
            INSERT INTO SEGMENTS (
                segment_id, chapter_id, series_id, chapter_number,
                segment_index, speaker_id, addressee_id,
                jp_source, baseline_output, official_en, confidence_score
            ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (
            segment_id, chapter_id, SERIES_ID, chapter_number,
            i, speaker, addressee,
            jp_text, baseline_translation, official, confidence
        ))
        inserted += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"Chapter {chapter_number}: {inserted} segments processed (baseline).")
    return inserted


def get_rrr_curve():
    """Query the current RRR decay curve. This is the VC slide."""
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        SELECT
            chapter_number,
            COUNT(*)                                    AS total_segments,
            SUM(CASE WHEN oracle_touched THEN 1 ELSE 0 END) AS touched,
            ROUND(SUM(CASE WHEN oracle_touched THEN 1 ELSE 0 END) / COUNT(*), 4) AS rrr
        FROM SEGMENTS
        WHERE series_id = %s
        GROUP BY chapter_number
        ORDER BY chapter_number
    """, (SERIES_ID,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


if __name__ == "__main__":
    # Smoke test with 3 fake segments
    test_segments = [
        {"jp": "俺は絶対に諦めない！", "speaker": "senku", "addressee": "chrome"},
        {"jp": "なるほどね。科学的に考えれば解決できる。", "speaker": "senku", "addressee": "chrome"},
        {"jp": "王様、お願いがございます。", "speaker": "chrome", "addressee": "senku"},
    ]
    test_official = [
        "I'll never give up!",
        "I see. If we think about it scientifically, we can solve it.",
        "My king, I have a request.",
    ]
    process_chapter(0, test_segments, test_official)
    print("\nRRR curve so far:")
    for row in get_rrr_curve():
        print(row)
