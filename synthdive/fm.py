"""Additional CC0 Yamaha hardware recordings and a separate Dexed bass."""
from .multisample import SampleLibrary

EA1 = ("tx81z_init_ea1", "tx81z_dirty_grand")
PITCHED = dict.fromkeys((*EA1, "lately_bass_dexed"), ("hit",))
UNPITCHED = {
    "tx81z_drums": (
        "kick", "kick_compressed", "kick_1", "snare_1_low", "snare_1_high", "snare_2_low", "snare_2_high",
        "extra_snare_1_short", "extra_snare_1_med", "extra_snare_1_long", "extra_snare_2_low", "extra_snare_2_high",
        "hat_low", "hat_high", "tom_1_low", "tom_1_med", "tom_1_high", "tom_2_low", "tom_2_med", "tom_2_high",
        "tom_3_low", "tom_3_med", "tom_3_high"),
    "tx81z_percussion": (
        "wood_block", "agogo_c", "agogo_f", "agogo_c_high", "shaker_low", "shaker_high", "timbales_low_c",
        "timbales_high_c", "hand_drum_low", "hand_drum_high", "timpani_low", "timpani_med", "timpani_high",
        "gong_1", "gong_2", "tube_bells"),
    "tx81z_fx": (
        "alarm", "birds", "efem_toms", "flight_sim", "gurgle", "helicopter", "hole_in_1", "malibunite",
        "noise_shot", "racing_car", "space_talk", "spc_midiot", "storm_wind", "traffic", "vocalnuts"),
}
RELEASE = {"tx81z_init_ea1": .16, "tx81z_dirty_grand": .42, "lately_bass_dexed": .2,
           "tx81z_drums": .19, "tx81z_percussion": .85, "tx81z_fx": .45}
BANK = SampleLibrary("fm", PITCHED, UNPITCHED, RELEASE)
