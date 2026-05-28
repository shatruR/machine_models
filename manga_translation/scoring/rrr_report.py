"""
RRR decay curve — the VC slide.
Run this after oracle review to see the moat forming.
"""
import snowflake.connector
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SNOWFLAKE_CONFIG, SERIES_ID


def get_rrr_curve(series_id: str = SERIES_ID) -> list[dict]:
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        SELECT
            chapter_number,
            COUNT(*)                                                AS total_segments,
            SUM(CASE WHEN oracle_touched = TRUE  THEN 1 ELSE 0 END) AS touched,
            SUM(CASE WHEN oracle_touched = FALSE THEN 1 ELSE 0 END) AS approved,
            ROUND(
                SUM(CASE WHEN oracle_touched = TRUE THEN 1 ELSE 0 END) /
                NULLIF(COUNT(*), 0),
            4) AS rrr
        FROM SEGMENTS
        WHERE series_id = %s
          AND oracle_touched IS NOT NULL
        GROUP BY chapter_number
        ORDER BY chapter_number
    """, (series_id,))
    cols = [d[0].lower() for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    cur.close()
    conn.close()
    return rows


def print_report(series_id: str = SERIES_ID):
    rows = get_rrr_curve(series_id)
    if not rows:
        print("No reviewed segments yet.")
        return

    print(f"\n{'='*55}")
    print(f"RRR DECAY CURVE — {series_id.upper()}")
    print(f"{'='*55}")
    print(f"{'Ch':>4}  {'Total':>6}  {'Touched':>8}  {'RRR':>6}")
    print(f"{'-'*55}")

    for r in rows:
        bar_len = int((r['rrr'] or 0) * 30)
        bar = '█' * bar_len + '░' * (30 - bar_len)
        print(f"{r['chapter_number']:>4}  {r['total_segments']:>6}  "
              f"{r['touched']:>8}  {float(r['rrr'] or 0):>5.1%}  {bar}")

    avg_rrr = sum(float(r['rrr'] or 0) for r in rows) / len(rows)
    first_rrr = float(rows[0]['rrr'] or 0)
    last_rrr  = float(rows[-1]['rrr'] or 0)

    print(f"\n  First chapter RRR:  {first_rrr:.1%}")
    print(f"  Last chapter RRR:   {last_rrr:.1%}")
    print(f"  Decay:              {first_rrr - last_rrr:.1%} reduction")
    print(f"  Average RRR:        {avg_rrr:.1%}")

    if first_rrr > 0:
        print(f"\n  Moat signal: {(first_rrr - last_rrr) / first_rrr:.0%} relative improvement")
        print(f"  (Competitor zero-shot baseline: flat ~70%+)")


def export_csv(series_id: str = SERIES_ID, path: str = "rrr_curve.csv"):
    import csv
    rows = get_rrr_curve(series_id)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["chapter_number", "total_segments", "touched", "approved", "rrr"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"Exported to {path}")


if __name__ == "__main__":
    print_report()
    export_csv()
