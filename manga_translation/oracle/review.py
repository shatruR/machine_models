"""
Oracle review interface.
Terminal-first. Simple, fast, no friction.
Oracle sees: JP source | baseline | structured | official (if exists)
Oracle decides: approve / correct / flag
Every correction feeds back into the segment + profile.
"""
import snowflake.connector
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SNOWFLAKE_CONFIG, SERIES_ID


def get_unreviewed_segments(chapter_number: int, limit: int = 20) -> list[dict]:
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        SELECT segment_id, chapter_number, segment_index,
               speaker_id, addressee_id,
               jp_source, baseline_output, structured_output, official_en
        FROM SEGMENTS
        WHERE series_id = %s
          AND chapter_number = %s
          AND structured_output IS NOT NULL
          AND oracle_touched IS NULL
        ORDER BY segment_index
        LIMIT %s
    """, (SERIES_ID, chapter_number, limit))
    cols = [d[0].lower() for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return rows


def mark_oracle_decision(segment_id: str, touched: bool, correction: str = None):
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        UPDATE SEGMENTS
        SET oracle_touched = %s, oracle_correction = %s
        WHERE segment_id = %s
    """, (touched, correction, segment_id))
    conn.commit()
    cur.close()
    conn.close()


def run_review_session(chapter_number: int):
    segments = get_unreviewed_segments(chapter_number)
    if not segments:
        print(f"No unreviewed segments in chapter {chapter_number}.")
        return

    print(f"\n{'='*70}")
    print(f"ORACLE REVIEW — Chapter {chapter_number} | {len(segments)} segments")
    print(f"Commands: [enter]=approve  [c]=correct  [s]=skip  [q]=quit")
    print(f"{'='*70}\n")

    approved = corrected = skipped = 0

    for seg in segments:
        print(f"[{seg['segment_index']:03d}] {seg['speaker_id']} → {seg['addressee_id']}")
        print(f"  JP:         {seg['jp_source']}")
        print(f"  Baseline:   {seg['baseline_output']}")
        print(f"  Structured: {seg['structured_output']}")
        if seg['official_en']:
            print(f"  Official:   {seg['official_en']}")
        print()

        cmd = input("  Decision: ").strip().lower()

        if cmd == "q":
            print("Session ended early.")
            break
        elif cmd == "s":
            skipped += 1
        elif cmd == "c":
            correction = input("  Enter correction: ").strip()
            mark_oracle_decision(seg['segment_id'], True, correction)
            corrected += 1
        else:
            # empty enter = approve structured output
            mark_oracle_decision(seg['segment_id'], False, None)
            approved += 1

        print()

    total_reviewed = approved + corrected
    rrr = corrected / total_reviewed if total_reviewed > 0 else 0
    print(f"\nSession summary — Chapter {chapter_number}")
    print(f"  Approved:  {approved}")
    print(f"  Corrected: {corrected}")
    print(f"  Skipped:   {skipped}")
    print(f"  RRR this session: {rrr:.1%}")


if __name__ == "__main__":
    chapter = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    run_review_session(chapter)
