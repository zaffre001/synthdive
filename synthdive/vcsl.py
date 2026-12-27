"""Recorded VCSL voices. The first articulation is the default."""
from .multisample import SampleLibrary

TX81Z = ("tx81z_clavisynth", "tx81z_fm_piano", "tx81z_piano_1")
WINDS = ("sustain", "vibrato", "staccato")
PITCHED = {
    **dict.fromkeys(TX81Z, ("hit",)),
    "tenor_sax": WINDS, "saxello": WINDS, "soprano_recorder": ("sustain", "staccato"),
    "alto_recorder": WINDS, "tenor_recorder": WINDS, "bass_recorder": WINDS,
    "small_ocarina": ("sustain", "staccato"), "ocarina": ("sustain", "vibrato"),
    "harmonica_c": ("sustain", "soft", "vibrato"),
    "harmonica_f": ("sustain", "accented", "vibrato", "hand_vibrato", "staccato"),
    "chromatic_harmonica": ("sustain", "accented", "vibrato"),
    "renaissance_organ": ("eight_foot", "four_foot", "full"), "yamaha_upright": ("hit",),
    "english_harpsichord": ("normal", "lute"), "flemish_harpsichord": ("low", "high"),
    "italian_harpsichord": ("normal",), "french_harpsichord": ("normal",),
    "folk_harp": ("pluck",), "strumstick": ("pluck",), "psaltery": ("pluck", "bow", "spiccato"),
    "dan_tranh": ("pluck", "vibrato", "tremolo"),
    "kalimba": ("pluck",), "kalimba_tanzania": ("pluck",), "mbira_mavembe": ("pluck",),
    "mbira_nyamaropa": ("pluck",), "nyunga_nyunga": ("pluck",),
    "balafon": ("traditional", "soft", "hard"), "vibraphone": ("soft", "hard", "bowed"),
    "hand_chimes": ("hit",), "tubular_glockenspiel": ("hit",), "wine_glass": ("fast", "slow"),
}
UNPITCHED = {
    "dan_tranh_gliss": ("up_medium", "down_medium", "up_slow", "down_slow", "up_swell", "down_swell"),
    "didgeridoo": ("drone", "short", "bark", "bark_down", "tap"),
    "frame_drum": ("large_hit", "large_mute", "large_hand", "small_hit", "small_mute", "small_hand"),
    "darbuka": ("hit_1", "hit_2", "hit_3", "hit_4", "hit_5"),
    "rope_snare": ("high", "low", "low_snares_off", "low_tight", "sidestick", "stick"),
    "woodblock": ("hit", "block_2", "block_3"), "handclap": ("solo", "group"),
    "nepalese_bells": ("bell_1", "bell_2", "bell_3"), "ocean_drum": ("swell",),
    "siren_whistle": ("blow",), "ball_whistle": ("short", "long"),
    "train_whistle": ("low_short", "low_med", "low_sus", "low_fall", "low_double", "mid_short"),
}
STYLES = PITCHED | UNPITCHED
RELEASE = {**dict.fromkeys(STYLES, .55), "tx81z_clavisynth": .065, "tx81z_fm_piano": .84,
           "tx81z_piano_1": .48, "yamaha_upright": .46, "renaissance_organ": .9,
           "vibraphone": 2.5, "tubular_glockenspiel": 1.3, "hand_chimes": 2.,
           "nepalese_bells": 3., "folk_harp": 1.7, "dan_tranh": 1., "ocean_drum": 2.}
BANK = SampleLibrary("vcsl", PITCHED, UNPITCHED, RELEASE)
