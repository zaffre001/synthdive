"""DX7 recordings and separately labelled software recreations."""
from .multisample import SampleLibrary

RECORDINGS = ("dx7_bass", "dx7_fx")
HEXTER = ("dx7_epiano_1_hexter", "dx7_epiano_bright_hexter", "dx7_bass_1_hexter")
DEXED = ("dx7_brass_7_dexed",)
PITCHED = dict.fromkeys(("dx7_bass", *HEXTER, *DEXED), ("hit",))
UNPITCHED = {"dx7_fx": ("flange", "echo")}
RELEASE = {"dx7_bass": .18, "dx7_fx": .85, "dx7_epiano_1_hexter": .4,
           "dx7_epiano_bright_hexter": 1.9, "dx7_bass_1_hexter": .5, "dx7_brass_7_dexed": .5}
BANK = SampleLibrary("dx7", PITCHED, UNPITCHED, RELEASE)
