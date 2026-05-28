"""
~200 yakuwarigo (role language) archetypes.
Characters inherit from the closest archetype and store only deltas.
Starting with the 20 most common in shonen manga — expand as needed.
"""

ARCHETYPES = {
    "shonen_hero": {
        "name": "Shonen Hero",
        "description": "Passionate, determined young male protagonist",
        "pronoun_jp": "ore",
        "register": "casual",
        "dialect": "standard",
        "final_particles": ["yo", "ze", "na"],
        "english_voice": "Direct, energetic, no contractions dropped mid-sentence. "
                         "Conviction on every line. Never formal."
    },
    "genius_eccentric": {
        "name": "Genius Eccentric",
        "description": "Hyper-intelligent character who speaks in absolutes and superlatives",
        "pronoun_jp": "ore",
        "register": "casual_superior",
        "dialect": "standard",
        "final_particles": ["na", "yo", "ze"],
        "english_voice": "Declarative sentences. Signature hyperbole ('10 billion percent'). "
                         "Dismissive of non-scientific thinking. Uses precise vocabulary casually."
    },
    "noble_warrior": {
        "name": "Noble Warrior",
        "description": "Formal, code-bound fighter. Speaks with weight and restraint.",
        "pronoun_jp": "watashi",
        "register": "formal",
        "dialect": "standard",
        "final_particles": ["da", "desu"],
        "english_voice": "Short sentences. No slang. Gravity on every word. "
                         "Formal address even to enemies."
    },
    "rough_young_male": {
        "name": "Rough Young Male",
        "description": "Hot-headed, informal, confrontational",
        "pronoun_jp": "ore",
        "register": "rough",
        "dialect": "standard",
        "final_particles": ["ze", "zo", "ya"],
        "english_voice": "Clipped sentences. Contractions. Aggression without profanity. "
                         "Challenge in every statement."
    },
    "kansai_casual": {
        "name": "Kansai Casual",
        "description": "Informal speaker from Kansai region — warm, direct, slightly comedic",
        "pronoun_jp": "ore/washi",
        "register": "casual",
        "dialect": "kansai",
        "final_particles": ["yan", "nen", "de", "wa"],
        "english_voice": "Warmer contractions, slightly looser syntax. "
                         "Wit over aggression. Distinct rhythm from standard casual."
    },
    "kansai_formal": {
        "name": "Kansai Formal",
        "description": "Respectful speaker who retains Kansai vocabulary in formal contexts",
        "pronoun_jp": "watashi",
        "register": "formal",
        "dialect": "kansai",
        "final_particles": ["dosu", "e", "oideyasu"],
        "english_voice": "Formal register but with warmth standard formal lacks. "
                         "Respect without coldness."
    },
    "warrior_female": {
        "name": "Warrior Female",
        "description": "Physically strong female character, direct, martial speech",
        "pronoun_jp": "atashi/watashi",
        "register": "casual_direct",
        "dialect": "standard",
        "final_particles": ["wa", "yo", "ne"],
        "english_voice": "Confident, not soft. Feminine markers without diminishment. "
                         "Physical confidence in sentence structure."
    },
    "manipulator": {
        "name": "Manipulator",
        "description": "Code-switcher — shifts register deliberately to control others",
        "pronoun_jp": "boku",
        "register": "variable",
        "dialect": "standard",
        "final_particles": ["ne", "yo", "desu"],
        "english_voice": "CRITICAL: register shifts are intentional character moves, not errors. "
                         "Formal-to-casual shifts signal manipulation. "
                         "Casual-to-formal signals threat or distance. Preserve every shift."
    },
    "wise_elder": {
        "name": "Wise Elder",
        "description": "Older authority figure, archaic or elevated register",
        "pronoun_jp": "washi",
        "register": "archaic_formal",
        "dialect": "archaic",
        "final_particles": ["ja", "jaro", "no"],
        "english_voice": "Measured pace. Archaic-adjacent without being incomprehensible. "
                         "Weight of experience in sentence length."
    },
    "cheerful_support": {
        "name": "Cheerful Support",
        "description": "Energetic secondary character, emotionally expressive",
        "pronoun_jp": "boku/ore",
        "register": "casual_warm",
        "dialect": "standard",
        "final_particles": ["yo", "ne", "sa"],
        "english_voice": "Exclamation points earned, not handed out. Warmth in address. "
                         "Enthusiasm that doesn't undercut stakes."
    },
    "cold_antagonist": {
        "name": "Cold Antagonist",
        "description": "Villain or rival who speaks with clinical detachment",
        "pronoun_jp": "watashi/ore",
        "register": "formal_cold",
        "dialect": "standard",
        "final_particles": ["da", "desu", "na"],
        "english_voice": "No warmth. Efficient sentences. "
                         "Contempt expressed through understatement not volume."
    },
    "rural_informal": {
        "name": "Rural Informal",
        "description": "Character from outside the city, dialect markers, salt-of-earth",
        "pronoun_jp": "ore/boku",
        "register": "casual",
        "dialect": "rural_generic",
        "final_particles": ["be", "sa", "da"],
        "english_voice": "Earthy vocabulary. Practical framing. "
                         "Honesty over polish. Not comedic unless the scene is."
    },
}


def get_archetype(archetype_id: str) -> dict:
    return ARCHETYPES.get(archetype_id, ARCHETYPES["shonen_hero"])


def list_archetypes() -> list[str]:
    return list(ARCHETYPES.keys())
