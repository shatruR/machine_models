import snowflake.connector
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SNOWFLAKE_CONFIG

DDL = """
CREATE TABLE IF NOT EXISTS SERIES (
    series_id       VARCHAR PRIMARY KEY,
    series_name     VARCHAR,
    language_source VARCHAR DEFAULT 'ja',
    language_target VARCHAR DEFAULT 'en',
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ARCHETYPES (
    archetype_id    VARCHAR PRIMARY KEY,
    name            VARCHAR,
    description     VARCHAR,
    pronoun_jp      VARCHAR,
    register        VARCHAR,
    dialect         VARCHAR,
    final_particles VARCHAR,
    example_chars   VARCHAR
);

CREATE TABLE IF NOT EXISTS CHARACTERS (
    character_id    VARCHAR PRIMARY KEY,
    series_id       VARCHAR,
    name_jp         VARCHAR,
    name_en         VARCHAR,
    archetype_id    VARCHAR,
    register_base   VARCHAR,
    register_range  VARCHAR,
    dialect         VARCHAR,
    pronoun_jp      VARCHAR,
    speech_tics     VARIANT,
    arc_state       VARCHAR DEFAULT 'initial',
    first_chapter   INTEGER,
    total_segments  INTEGER DEFAULT 0,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS RELATIONSHIPS (
    relationship_id VARCHAR PRIMARY KEY,
    series_id       VARCHAR,
    speaker_id      VARCHAR,
    addressee_id    VARCHAR,
    register_shift  INTEGER DEFAULT 0,
    address_form    VARCHAR,
    notes           VARCHAR,
    updated_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS CHAPTERS (
    chapter_id      VARCHAR PRIMARY KEY,
    series_id       VARCHAR,
    chapter_number  INTEGER,
    title           VARCHAR,
    total_segments  INTEGER DEFAULT 0,
    processed_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS SEGMENTS (
    segment_id          VARCHAR PRIMARY KEY,
    chapter_id          VARCHAR,
    series_id           VARCHAR,
    chapter_number      INTEGER,
    segment_index       INTEGER,
    speaker_id          VARCHAR,
    addressee_id        VARCHAR,
    jp_source           VARCHAR,
    baseline_output     VARCHAR,
    structured_output   VARCHAR,
    official_en         VARCHAR,
    oracle_touched      BOOLEAN DEFAULT FALSE,
    oracle_correction   VARCHAR,
    confidence_score    FLOAT,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS DECISIONS (
    decision_id     VARCHAR PRIMARY KEY,
    series_id       VARCHAR,
    jp_term         VARCHAR,
    en_canonical    VARCHAR,
    context         VARCHAR,
    decided_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""

def setup():
    conn = snowflake.connector.connect(**SNOWFLAKE_CONFIG)
    cur  = conn.cursor()
    for statement in DDL.strip().split(";"):
        statement = statement.strip()
        if statement:
            print(f"Running: {statement[:60]}...")
            cur.execute(statement)
    conn.commit()
    cur.close()
    conn.close()
    print("\nAll tables created successfully.")

if __name__ == "__main__":
    setup()
