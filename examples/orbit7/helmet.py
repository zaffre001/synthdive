"""Second pass: physical events in the bay, a separate dry helmet receiver."""
from synthdive.sfx_styles import sound, tone
from .sounds import DURATION


def mechanism(action):
    # The wrist switch is close and left of centre. The heavier cell locks to the chest.
    if action == "move":
        return [
            sound("pen", .002, .052, 1.21, start=.152, rate=.86, highpass=280, pan=-.24),
            sound("key_press", .002, .045, .79, rate=.71, lowpass=2460, decay=.033, pan=-.22),
            sound("paper", .004, .057, .76, start=.447, rate=.91, highpass=900, pan=-.18),
            sound("mouse", .029, .039, .36, rate=.91, lowpass=5730, pan=-.21),
        ]
    if action == "confirm":
        return [
            sound("switch_on", .002, .118, .95, rate=.84, pan=-.22),
            sound("key_press", .004, .091, .89, rate=.63, lowpass=2000, pan=-.24),
            sound("door_latch", .058, .14, .86, start=.177, rate=.74, highpass=168, pan=-.13),
            sound("pen", .071, .108, .94, start=2.157, rate=.97, pan=-.11),
            sound("keys", .079, .101, .41, start=.776, rate=.6, highpass=1600, pan=-.14),
        ]
    if action == "cancel":
        return [
            sound("switch_off", .002, .076, .56, rate=.79, pan=-.21),
            sound("zipper", .009, .139, .37, start=.123, reverse=True, rate=1.24,
                  highpass=380, lowpass=2700, lowpass_end=1060, release=.032, pan=-.23),
            sound("paper", .006, .11, 1.13, start=.447, rate=.73, reverse=True,
                  lowpass=2420, release=.066, pan=-.27),
            sound("drawer", .128, .105, .77, rate=.93, lowpass=1240, pan=-.24),
            sound("switch_off", .142, .12, .98, rate=.63, lowpass=3170, pan=-.15),
        ]
    if action == "pickup":
        return [
            sound("paper", 0, .163, 1.3, start=.399, rate=.62, pan=-.24),
            sound("door_open", .003, .212, .76, start=1.88, rate=1.11, lowpass=2450, pan=-.19),
            sound("zipper", .047, .193, .58, start=.052, rate=.77, highpass=260,
                  lowpass=3300, attack=.048, release=.084, pan=-.1),
            sound("keys", .127, .164, .81, start=.718, rate=.59, highpass=1480),
            sound("drawer", .248, .174, .96, rate=.58, lowpass=2270),
            sound("door_latch", .247, .154, 1.16, start=.18, rate=.72),
            sound("door_knock", .247, .19, 1, start=.21, rate=.5, lowpass=983),
            sound("pen", .351, .185, 1.34, start=2.147, rate=.61, pan=.2),
            sound("switch_on", .363, .136, .94, rate=.85, pan=.18),
            sound("pink_noise", .365, .067, .87, start=1.34, highpass=490, lowpass=6090,
                  lowpass_end=1170, release=.232, pan=.26),
            sound("tape_rewind", .41, .143, .38, start=.647, rate=1.77, highpass=650,
                  attack=.033, release=.119, pan=.16),
        ]
    if action == "attack":
        # Discharge at 43 ms, reflected crack, return stroke and pressure relief.
        return [
            sound("switch_on", .001, .08, .79, rate=.96, pan=.18),
            sound("door_latch", .001, .089, .86, start=.178, rate=1.08, pan=.23),
            sound("gunshot", .037, .272, 1.43, rate=1.03, highpass=106, lowpass=8280,
                  release=.18, pan=.135),
            sound("gunshot", .039, .283, 1.37, rate=.55, lowpass=1620, release=.355, pan=.045),
            sound("bomb", .043, .251, 1.63, start=.262, rate=1.32, lowpass=241, release=.42),
            sound("white_noise", .043, .024, 1.49, highpass=1280, lowpass=8360,
                  lowpass_end=2140, decay=.033, release=.103, pan=.17),
            sound("gunshot", .093, .161, .5, rate=.89, highpass=336, lowpass=3690,
                  release=.136, pan=-.72),
            sound("thunder", .108, .19, .65, start=.41, rate=1.64, lowpass=1620, release=.38, pan=.6),
            sound("pink_noise", .134, .089, 1.07, start=2.11, highpass=840, lowpass=6900,
                  lowpass_end=1550, attack=.039, release=.262, pan=.33),
            sound("door_latch", .211, .193, .96, start=.168, rate=.68, pan=.16),
            sound("keys", .215, .128, .84, start=.739, rate=.86, highpass=1950, pan=.23),
            sound("pen", .318, .126, 1.23, start=.149, rate=.62, pan=.27),
        ]
    if action == "hurt":
        # Near-field side impact, pressure inside the helmet and a short electrical arc.
        return [
            sound("pebble", 0, .173, 1.48, start=.085, rate=.93, highpass=110, pan=-.45),
            sound("door_knock", 0, .281, 1.41, start=.211, rate=.42, lowpass=814),
            sound("footstep", .001, .137, 1.03, start=.068, rate=.57, lowpass=570, release=.26),
            sound("thunder", 0, .232, 1.84, start=.47, rate=.61, lowpass=273, release=.42),
            sound("glass", .001, .17, .61, start=.044, rate=.48, highpass=700, decay=.076, pan=-.38),
            sound("white_noise", .007, .071, 1.03, highpass=240, lowpass=7390,
                  lowpass_end=375, release=.186, pan=-.36),
            sound("keys", .032, .232, .69, start=.774, rate=.55, lowpass=1740, pan=-.23),
            sound("bomb", .014, .187, 1.12, start=.273, rate=1.47, lowpass=315, release=.236),
            sound("wood_creak", .088, .257, .94, start=.333, rate=.46, lowpass=1130, pan=.13),
            sound("fire", .004, .237, 1.2, start=2, rate=1.66, highpass=1600, release=.188, pan=-.23),
            sound("pink_noise", .051, .182, .72, start=.491, highpass=150, lowpass=1040,
                  lowpass_end=217, release=.336),
            sound("paper", .413, .195, 1.36, start=.452, rate=.71, highpass=517,
                  lowpass=2300, attack=.054, release=.17, pan=.22),
        ]
    raise ValueError(action)


def receiver(action):
    # The opening transient and trailing squelch are only present while the set is keyed.
    on, off = {
        "move": (.009, .049), "confirm": (.067, .232), "cancel": (.01, .133),
        "pickup": (.358, .665), "attack": (.036, .161), "hurt": (.109, .756),
    }[action]
    events = [
        sound("white_noise", on, off-on, .26, start=1.72, highpass=520, lowpass=3050,
              swell=9, swell_depth=.43, release=.009),
        sound("pink_noise", on, .016, .84, start=.45, highpass=630, lowpass=3140,
              lowpass_end=1250, resonance=.34, release=.034),
        sound("fire", on, off-on, .74, start=1.886, rate=1.39, highpass=1050, release=.018),
        sound("white_noise", off, .019, 1.05, start=.921, highpass=570, lowpass=2540,
              lowpass_end=1320, resonance=.27, release=.02),
        sound("switch_off", off+.023, .033, .31, rate=1.44, lowpass=3000),
    ]
    if action == "move":
        events.append(tone("sine", .016, 1740, .019, .095))
    if action == "confirm":
        events.extend([tone("triangle", .104, 870, .077, .145),
                       tone("sine", .106, 1740, .045, .059)])
    if action == "cancel":
        events += [sound("pink_noise", .013, .106, .76, start=.919, highpass=400, lowpass=2070, lowpass_end=830),
                   tone("triangle", .039, 510, .065, .074)]
    if action == "pickup":
        # Packet noise followed by a single acknowledgement, no ascending scale.
        for i, hz in enumerate((1160, 1760, 1160, 1160, 1760, 1160)):
            events.append(tone("triangle", .398+.014*i, hz, .016, .107))
        events.append(tone("sine", .529, 1160, .069, .125))
    if action == "attack":
        events += [sound("match", .044, .112, .87, rate=1.24),
                   sound("fire", .068, .056, .96, start=2.21, rate=1.6)]
    if action == "hurt":
        # Keep the four onsets as short, short, long, long alarm pulses.
        for at, length in ((.111, .037), (.194, .041), (.326, .096), (.472, .121)):
            events += [sound("white_noise", at, .026, .69, start=at, highpass=1300, release=.029),
                       tone("triangle", at+.001, 686, length, .158),
                       tone("sine", at+.002, 741, length, .074)]
        events.append(sound("fire", .591, .11, .88, start=2.43, rate=1.32, release=.087))
    return events


def sources(action):
    return {name: dict(kind="sfx", length=DURATION[action], seed=7, peak_db=-2,
                       events=[dict(e, at=max(.003, e["at"])) for e in generate(action)])
            for name, generate in (("body", mechanism), ("radio", receiver))}


# Final peak, receiver level (dB), exterior low pass, room send and decay.
MIX = {
    "move":    (-5.5, -11, 4570, .06, .2),
    "confirm": (-5.5, -3, 5200, .12, .24),
    "cancel":  (-4.7, -5, 4570, .11, .23),
    "pickup":  (-5.6, -4, 5600, .22, .48),
    "attack":  (-3.8, -7, 8190, .38, .62),
    "hurt":    (-1.6, -4, 4750, .16, .42),
}


def mix_score(action):
    peak, trim, cutoff, room, decay = MIX[action]
    body = dict(lowpass=cutoff, reverb_send=1)
    if action in ("attack", "pickup"):
        body["chain"] = [dict(type="delay", mode="ping_pong", ms=38 if action == "attack" else 19,
                              feedback=.18, mix=.18 if action == "attack" else .095)]
    radio = dict(highpass=410, lowpass=3010, reverb_send=0,
                 chain=[dict(type="overdrive", drive=.32, tone=.18, level_db=trim)])
    parts = {k: dict(layers=[dict(voice="sampler", sample=k)], effects=fx)
             for k, fx in (("body", body), ("radio", radio))}
    return dict(kind="sfx", seed=7, length=DURATION[action], peak_db=peak, room=room,
                reverb_seconds=decay, soft_clip=1.85,
                samples={k: dict(file=f"stems/{action}-{k}.wav") for k in parts}, parts=parts,
                events=[dict(part=k, at=0, attack=.0004, release=0) for k in parts])

def without_radio(project, folder):
    """Keep the final gain of the full mix when muting the receiver."""
    import math
    import numpy as np
    from synthdive.engine import mix_project

    muted = dict(project, events=[e for e in project["events"] if e["part"] != "radio"])
    peak = np.abs(mix_project(project, base_dir=folder)).max()
    dry = np.abs(mix_project(muted, base_dir=folder)).max()
    muted["peak_db"] += 20*math.log10(dry/peak)
    return muted
