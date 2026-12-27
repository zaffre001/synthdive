"""Additional VSCO 2 CE instruments, with per-take tuning and recorded releases."""
from .multisample import SampleLibrary

# First articulation is the default. Organ registration is explicit, independent
# of velocity. Each section has its own recorded vibrato sustains.
BOWS = ("vibrato", "pizzicato", "spiccato", "tremolo")
PITCHED = {
    "solo_violin": BOWS, "solo_contrabass": ("sustain", *BOWS),
    "violin_section": BOWS, "viola_section": BOWS, "cello_section": BOWS,
    "piccolo": ("sustain", "staccato"), "muted_horn": ("mute",),
    "muted_trumpet": ("straight", "harmon"),
    "pipe_organ": ("quiet", "full", "pedal_quiet", "pedal_full"),
    "upright_piano": ("hit",), "player_piano": ("hit",),
    "xylophone": ("hit",), "tubular_bells": ("hit",),
}
UNPITCHED = {
    "anvil": ("hit",), "brake_drum": ("hammer",), "gong": ("hit", "scrape"),
    "bell_tree": ("stroke", "scrape", "metal", "wood"), "finger_cymbals": ("hit",),
    "agogo": ("bell_1", "bell_2", "bell_3"), "sleigh_bells": ("hit", "jingle", "shake"),
    "flexatone": ("shake", "fast", "long", "slap"), "vibraslap": ("hit",),
    "guiro": ("scrape", "fast", "slow", "hit", "short", "long"),
    "log_drum": ("low", "high"), "ratchet": ("crank", "fast", "slow"),
    "maracas": ("hit", "shake"), "cabasa": ("shake", "roll"), "slapstick": ("snap",),
    "tenor_drum": ("low", "high"), "large_drum": ("mallet", "hand", "sticks", "brush", "rimshot"),
}
STYLES = PITCHED | UNPITCHED
RELEASE = {**dict.fromkeys(STYLES, .7), "pipe_organ": 1., "piccolo": .45, "xylophone": .52,
           "upright_piano": .43, "player_piano": .46, "tubular_bells": 6., "gong": 8.,
           "bell_tree": 3., "finger_cymbals": 3.}


BANK = SampleLibrary("vsco", PITCHED, UNPITCHED, RELEASE)
# Retain the original VSCO API for callers and sample exporters.
catalog = BANK.catalog
zones = BANK.zones
limits_for = BANK.limits_for
validate = BANK.validate
select = BANK.select
plan = BANK.plan
stroke = BANK.stroke


def handles(event):
    voice = event.get("voice")
    return isinstance(voice, str) and voice in STYLES
