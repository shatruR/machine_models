"""
Voice profile CRUD against Snowflake.
Profiles are data, not agents.
"""
import json
import uuid
import snowflake.connector
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SNOWFLAKE_CONFIG, SERIES_ID
from profiles.archetypes import get_archetype

# Dr. Stone seed profiles — bootstrapped manually, refined by oracle over time
DR_STONE_PROFILES = [
    # --- Early village cast (vol 1-3, Stone Wars era) ---
    {
        "character_id": "dr_stone_yuzuriha",
        "series_id":    SERIES_ID,
        "name_jp":      "ゆずりは",
        "name_en":      "Yuzuriha",
        "archetype_id": "cheerful_support",
        "register_base": "casual_warm",
        "register_range": "casual_warm,formal",
        "dialect":       "standard",
        "pronoun_jp":    "watashi",
        "speech_tics":   json.dumps({
            "patterns": ["emotional expressiveness", "concern for others foregrounded",
                         "softens conflict between characters"],
            "never": ["aggression", "dismissal"]
        }),
        "arc_state":     "initial",
        "first_chapter": 1,
    },
    {
        "character_id": "dr_stone_kinro",
        "series_id":    SERIES_ID,
        "name_jp":      "キンロウ",
        "name_en":      "Kinro",
        "archetype_id": "noble_warrior",
        "register_base": "formal",
        "register_range": "formal,formal",
        "dialect":       "standard",
        "pronoun_jp":    "watashi",
        "speech_tics":   json.dumps({
            "patterns": ["rule-first reasoning", "duty over emotion",
                         "stiff even in casual contexts", "never uses contractions"],
            "never": ["slang", "casual address", "jokes"]
        }),
        "arc_state":     "initial",
        "first_chapter": 3,
    },
    {
        "character_id": "dr_stone_ginro",
        "series_id":    SERIES_ID,
        "name_jp":      "ギンロウ",
        "name_en":      "Ginro",
        "archetype_id": "cheerful_support",
        "register_base": "casual",
        "register_range": "casual,rough",
        "dialect":       "standard",
        "pronoun_jp":    "ore",
        "speech_tics":   json.dumps({
            "patterns": ["cowardice masked as bravado", "immediate reversal when scared",
                         "follows Kinro's speech patterns then breaks from them for comedy"],
            "never": ["genuine heroism without being called out later"]
        }),
        "arc_state":     "initial",
        "first_chapter": 3,
    },
    {
        "character_id": "dr_stone_magma",
        "series_id":    SERIES_ID,
        "name_jp":      "マグマ",
        "name_en":      "Magma",
        "archetype_id": "rough_young_male",
        "register_base": "rough",
        "register_range": "rough,rough",
        "dialect":       "standard",
        "pronoun_jp":    "ore",
        "speech_tics":   json.dumps({
            "patterns": ["dominance assertion in every line", "contempt for science/weakness",
                         "short declarative threats"],
            "never": ["deference", "uncertainty", "complex sentences"]
        }),
        "arc_state":     "initial",
        "first_chapter": 4,
    },
    {
        "character_id": "dr_stone_kaseki",
        "series_id":    SERIES_ID,
        "name_jp":      "カセキ",
        "name_en":      "Kaseki",
        "archetype_id": "wise_elder",
        "register_base": "archaic_formal",
        "register_range": "archaic_formal,casual_warm",
        "dialect":       "archaic",
        "pronoun_jp":    "washi",
        "speech_tics":   json.dumps({
            "patterns": ["craft pride foremost", "emotional when talking about artisanship",
                         "archaic patterns soften when excited about a new creation"],
        }),
        "arc_state":     "initial",
        "first_chapter": 5,
    },
]
    {
        "character_id": "dr_stone_senku",
        "series_id":    SERIES_ID,
        "name_jp":      "千空",
        "name_en":      "Senku",
        "archetype_id": "genius_eccentric",
        "register_base": "casual_superior",
        "register_range": "casual_superior,casual",
        "dialect":       "standard",
        "pronoun_jp":    "ore",
        "speech_tics":   json.dumps({
            "signature_phrases": ["10 billion percent", "exactly", "get excited"],
            "patterns": ["declarative statements as questions", "scientific precision mid-battle"],
            "never": ["apologizes sincerely", "expresses doubt about science"]
        }),
        "arc_state":     "initial",
        "first_chapter": 1,
    },
    {
        "character_id": "dr_stone_tsukasa",
        "series_id":    SERIES_ID,
        "name_jp":      "司",
        "name_en":      "Tsukasa",
        "archetype_id": "noble_warrior",
        "register_base": "formal",
        "register_range": "formal,formal",
        "dialect":       "standard",
        "pronoun_jp":    "watashi",
        "speech_tics":   json.dumps({
            "patterns": ["philosophical framing", "nature metaphors", "long sentences for judgements"],
            "never": ["slang", "exclamations", "informal address to anyone"]
        }),
        "arc_state":     "initial",
        "first_chapter": 1,
    },
    {
        "character_id": "dr_stone_chrome",
        "series_id":    SERIES_ID,
        "name_jp":      "クロム",
        "name_en":      "Chrome",
        "archetype_id": "rough_young_male",
        "register_base": "casual",
        "register_range": "casual,rough",
        "dialect":       "rural_generic",
        "pronoun_jp":    "ore",
        "speech_tics":   json.dumps({
            "patterns": ["enthusiasm about science/craft", "challenges as compliments"],
            "address": {"senku": "informal+respect hybrid"}
        }),
        "arc_state":     "initial",
        "first_chapter": 1,
    },
    {
        "character_id": "dr_stone_kohaku",
        "series_id":    SERIES_ID,
        "name_jp":      "コハク",
        "name_en":      "Kohaku",
        "archetype_id": "warrior_female",
        "register_base": "casual_direct",
        "register_range": "casual_direct,formal",
        "dialect":       "standard",
        "pronoun_jp":    "atashi",
        "speech_tics":   json.dumps({
            "patterns": ["combat metaphors in non-combat speech", "protective instinct explicit"],
        }),
        "arc_state":     "initial",
        "first_chapter": 1,
    },
    {
        "character_id": "dr_stone_gen",
        "series_id":    SERIES_ID,
        "name_jp":      "ゲン",
        "name_en":      "Gen",
        "archetype_id": "manipulator",
        "register_base": "casual_warm",
        "register_range": "formal,rough",
        "dialect":       "standard",
        "pronoun_jp":    "boku",
        "speech_tics":   json.dumps({
            "CRITICAL": "register shifts are deliberate manipulation, not errors",
            "patterns": [
                "goes formal when threatening",
                "goes extra casual when lying",
                "uses -kun/-chan strategically to establish superiority"
            ],
        }),
        "arc_state":     "initial",
        "first_chapter": 5,
    },
]


def seed_profiles():
    """Insert Dr. Stone seed profiles if they don't exist."""
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()

    # Ensure series record exists
    cur.execute("""
        INSERT INTO SERIES (series_id, series_name)
        SELECT %s, %s
        WHERE NOT EXISTS (SELECT 1 FROM SERIES WHERE series_id = %s)
    """, (SERIES_ID, "Dr. Stone", SERIES_ID))

    for p in DR_STONE_PROFILES:
        cur.execute("""
            INSERT INTO CHARACTERS (
                character_id, series_id, name_jp, name_en, archetype_id,
                register_base, register_range, dialect, pronoun_jp, speech_tics,
                arc_state, first_chapter
            )
            SELECT %s,%s,%s,%s,%s,%s,%s,%s,%s,PARSE_JSON(%s),%s,%s
            WHERE NOT EXISTS (SELECT 1 FROM CHARACTERS WHERE character_id = %s)
        """, (
            p["character_id"], p["series_id"], p["name_jp"], p["name_en"],
            p["archetype_id"], p["register_base"], p["register_range"],
            p["dialect"], p["pronoun_jp"], p["speech_tics"],
            p["arc_state"], p["first_chapter"], p["character_id"]
        ))
        print(f"  Seeded: {p['name_en']}")

    conn.commit()
    cur.close()
    conn.close()
    print("Profile seeding complete.")


def get_profile(character_id: str) -> dict | None:
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        SELECT c.*, a.english_voice, a.description AS archetype_description
        FROM CHARACTERS c
        LEFT JOIN ARCHETYPES a ON c.archetype_id = a.archetype_id
        WHERE c.character_id = %s
    """, (character_id,))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        return None
    cols = [d[0].lower() for d in cur.description]
    cur.close()
    conn.close()
    return dict(zip(cols, row))


def get_profile_by_name(name_en: str, series_id: str = SERIES_ID) -> dict | None:
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute("""
        SELECT * FROM CHARACTERS
        WHERE LOWER(name_en) = LOWER(%s) AND series_id = %s
    """, (name_en, series_id))
    row = cur.fetchone()
    if not row:
        cur.close()
        conn.close()
        return None
    cols = [d[0].lower() for d in cur.description]
    cur.close()
    conn.close()
    profile = dict(zip(cols, row))
    # Merge in archetype english_voice
    archetype = get_archetype(profile.get("archetype_id", "shonen_hero"))
    profile["english_voice"] = archetype.get("english_voice", "")
    return profile


def update_profile_from_oracle(character_id: str, field: str, value: str):
    """Oracle correction feeds directly back into the profile."""
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    cur.execute(f"""
        UPDATE CHARACTERS SET {field} = %s
        WHERE character_id = %s
    """, (value, character_id))
    conn.commit()
    cur.close()
    conn.close()


if __name__ == "__main__":
    seed_profiles()
