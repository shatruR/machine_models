"""
Data ingestion helper.
Accepts a simple JSON format for manga chapters.
Use this to load chapters from whatever text source you have.

Expected JSON format per chapter:
{
  "chapter_number": 1,
  "title": "Stone World",
  "segments": [
    {
      "jp": "...",
      "speaker": "senku",
      "addressee": "chrome",
      "official_en": "..."   <- optional, from Viz
    }
  ]
}
"""
import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pipeline.baseline   import process_chapter
from pipeline.structured import run_structured_on_chapter


def load_chapter_file(filepath: str):
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    chapter_number = data["chapter_number"]
    segments       = data["segments"]
    official_en    = [s.get("official_en") for s in segments]

    print(f"\nIngesting chapter {chapter_number}: {data.get('title', '')} ({len(segments)} segments)")

    # Step 1: baseline (zero-shot, Haiku)
    process_chapter(chapter_number, segments, official_en)

    # Step 2: structured (conditioned, Sonnet)
    run_structured_on_chapter(chapter_number)

    print(f"Chapter {chapter_number} ready for oracle review.")
    print(f"Run: python oracle/review.py {chapter_number}")


def load_all_chapters(directory: str):
    """Load all chapter JSON files from a directory, in order."""
    files = sorted([
        f for f in os.listdir(directory) if f.endswith(".json")
    ])
    for filename in files:
        filepath = os.path.join(directory, filename)
        load_chapter_file(filepath)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest.py <chapter.json OR directory/>")
        sys.exit(1)

    target = sys.argv[1]
    if os.path.isdir(target):
        load_all_chapters(target)
    else:
        load_chapter_file(target)
