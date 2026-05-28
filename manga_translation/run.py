"""
Master runner. Run this first to verify everything is wired up.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def cmd_setup():
    from pipeline.setup_snowflake import setup
    setup()
    from profiles.character_store import seed_profiles
    seed_profiles()

def cmd_test():
    """End-to-end smoke test with 3 fake segments."""
    from pipeline.baseline   import process_chapter
    from pipeline.structured import run_structured_on_chapter
    from oracle.review       import run_review_session
    from scoring.rrr_report  import print_report

    test_segments = [
        {"jp": "俺は絶対に諦めない！", "speaker": "senku", "addressee": "chrome",
         "official_en": "I'll never give up!"},
        {"jp": "なるほどね。科学的に考えれば解決できる。10,000,000,000%確実だ。",
         "speaker": "senku", "addressee": "chrome",
         "official_en": "I see. If we think about it scientifically, we can solve it. 10 billion percent certain."},
        {"jp": "ねえ、センクーくん。本当にそれでいいの？", "speaker": "gen", "addressee": "senku",
         "official_en": "Hey now, Senku-kun. Is that really okay?"},
    ]
    official = [s["official_en"] for s in test_segments]

    print("\n--- Step 1: Baseline translation ---")
    process_chapter(999, test_segments, official)

    print("\n--- Step 2: Structured translation ---")
    run_structured_on_chapter(999)

    print("\n--- Step 3: Oracle review (chapter 999) ---")
    run_review_session(999)

    print("\n--- Step 4: RRR report ---")
    print_report()

def cmd_report():
    from scoring.rrr_report import print_report
    print_report()

def cmd_ingest(path: str):
    from pipeline.ingest import load_chapter_file, load_all_chapters
    import os
    if os.path.isdir(path):
        load_all_chapters(path)
    else:
        load_chapter_file(path)

def cmd_review(chapter: int):
    from oracle.review import run_review_session
    run_review_session(chapter)


COMMANDS = {
    "setup":   (cmd_setup,  "Create Snowflake tables + seed Dr. Stone profiles"),
    "test":    (cmd_test,   "End-to-end smoke test with 3 fake segments"),
    "report":  (cmd_report, "Print RRR decay curve"),
    "ingest":  (cmd_ingest, "Ingest chapter JSON file or directory"),
    "review":  (cmd_review, "Run oracle review for a chapter number"),
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("Usage: python run.py <command> [args]")
        print("\nCommands:")
        for cmd, (_, desc) in COMMANDS.items():
            print(f"  {cmd:<10} {desc}")
        sys.exit(0)

    cmd = sys.argv[1]
    fn, _ = COMMANDS[cmd]

    if cmd == "ingest":
        fn(sys.argv[2])
    elif cmd == "review":
        fn(int(sys.argv[2]))
    else:
        fn()
