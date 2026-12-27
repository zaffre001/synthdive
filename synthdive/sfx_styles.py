"""Same six game events, different materials, motion and feedback timing."""
import random

from .foley import hit


ACTIONS = ("move", "confirm", "cancel", "pickup", "attack", "hurt")


def tone(voice, at, pitch, duration, gain, **params):
    return dict(voice=voice, at=at, pitch=pitch, duration=duration, gain=gain, **params)


def sound(clip, at, duration, gain, **params):
    return dict(voice="foley", clip=clip, at=at, duration=duration, gain=gain, **params)


def cartoon(action, ratio):
    """A soft pop for the controls, elastic motion for the characters."""
    def pop(t, pitch, gain):
        return tone("sine", t, pitch*ratio, .068, gain, end_pitch=pitch*2.35*ratio, attack=.003)

    if action == "move":
        return .135, [
            pop(0, 435, .48),
            tone("marimba", .003, "C6", .03, .68, velocity=72, release=.036),
            sound("wood_tap", 0, .043, .22, rate=1.65*ratio, decay=.015),
        ]
    if action == "confirm":
        return .35, [
            pop(0, 412, .35), pop(.078, 620, .47),
            tone("marimba", .004, "C5", .064, .91, velocity=85, release=.061),
            tone("marimba", .081, "G5", .107, 1.04, velocity=87, release=.095),
            tone("pluck", .107, "G6", .142, .12),
        ]
    if action == "cancel":
        return .39, [
            tone("triangle", 0, 735*ratio, .088, .32, end_pitch=418*ratio),
            tone("sine", .085, 395*ratio, .169, .48, end_pitch=134*ratio),
            tone("pizzicato", .092, "C3", .118, .93, velocity=86, release=.09),
            sound("wood_tap", .09, .064, .23, rate=.83*ratio),
        ]
    if action == "pickup":
        events = [pop(0, 354, .29)]
        for i, p in enumerate(("C5", "E5", "G5", "C6")):
            at = (.012, .078, .14, .215)[i]
            events.append(tone("marimba", at, p, .12, .94, velocity=85, release=.155))
            events.append(tone("bell", at+.012, p, .28, .158, pan=(-1)**i*.13))
        return .74, events + [tone("bell", .239, "C7", .376, .075)]
    if action == "attack":
        # Slide up to the top of the wind-up, then whip past the listener.
        return .43, [
            tone("sine", 0, 347*ratio, .155, .28, end_pitch=1070*ratio, attack=.064, pan=-.24),
            tone("sine", .128, 1100*ratio, .078, .13, end_pitch=570*ratio, attack=.014, pan=.19),
            sound("white_noise", .042, .11, .73, start=.37, lowpass=7100, lowpass_end=930,
                  resonance=.52, attack=.068, release=.076),
            sound("pink_noise", .054, .104, 1.71, highpass=140, lowpass=2110, lowpass_end=365,
                  resonance=.37, attack=.057, release=.109, pan=.17),
            sound("match", .142, .059, .45, rate=1.66*ratio, highpass=1750),
            sound("paper", .121, .112, 1.05, start=.404, rate=1.65*ratio, highpass=720, pan=.33),
        ]
    # A slap precedes a spring ringing down in ever smaller bounces.
    events = [sound("wood_tap", 0, .088, .73, rate=.81*ratio),
              tone("noise", .001, 7600, .086, .93),
              tone("kick", 0, 50, .17, .62)]
    for i, (a, b) in enumerate(((475, 148), (166, 358), (346, 135), (146, 251), (244, 126))):
        events.append(tone("triangle", .024+i*.074, a*ratio, .094, .63*.76**i,
                           end_pitch=b*ratio, attack=.011))
    return .538, events


def realistic(action, ratio):
    """Physical controls, a metal clasp, a blade moving through air and a padded impact."""
    def switch(at, gain):
        return sound("key_press", at, .042, gain, rate=1.18*ratio, highpass=190,
                     lowpass=6300, decay=.019, release=.014)

    if action == "move":
        return .125, [
            switch(0, .69),
            sound("mouse", 0, .038, .35, start=hit("mouse"), rate=1.22*ratio, highpass=1900),
            sound("paper", .003, .049, .67, start=.41, rate=1.36*ratio, highpass=1400, decay=.03),
        ]
    if action == "confirm":
        return .26, [
            switch(0, .84),
            sound("switch_on", 0, .082, .46, rate=.95*ratio, highpass=700),
            sound("wood_tap", .006, .065, .37, rate=.95*ratio, lowpass=1700),
            sound("door_latch", .082, .11, .68, start=.186, rate=1.18*ratio, highpass=240),
            sound("switch_off", .087, .086, .36, rate=1.16*ratio, lowpass=3600),
        ]
    if action == "cancel":
        return .36, [
            sound("paper", 0, .152, 1.4, start=.386, rate=1.14*ratio, highpass=820,
                  lowpass=7800, lowpass_end=1850, attack=.006, release=.064),
            sound("drawer", .098, .129, .66, rate=.81*ratio, lowpass=1600),
            sound("door_knock", .112, .115, .57, start=.21, rate=.92*ratio, lowpass=1450),
            sound("switch_off", .119, .068, .28, rate=.77*ratio, highpass=1250),
        ]
    if action == "pickup":
        return .67, [
            sound("paper", 0, .135, .69, start=.48, rate=.86*ratio, highpass=410, release=.08),
            sound("coin", .03, .247, .83, start=hit("coin"), rate=1.02*ratio, highpass=830),
            sound("keys", .06, .27, .64, start=.753, rate=1.13*ratio, highpass=1350, pan=.12),
            sound("keys", .19, .184, .43, start=1.37, rate=.85*ratio, highpass=800, pan=-.12),
            sound("footstep", .21, .13, .29, rate=1.32*ratio, lowpass=930, release=.086),
        ]
    if action == "attack":
        return .51, [
            sound("match", 0, .055, .29, rate=1.13*ratio, highpass=900, pan=-.32),
            sound("paper", .006, .109, 1.14, start=.395, rate=1.41*ratio,
                  highpass=540, lowpass=5100, attack=.012, release=.06, pan=-.22),
            sound("pink_noise", 0, .097/ratio, 1.59, start=1.4, highpass=115, lowpass=420,
                  lowpass_end=1580, resonance=.29, attack=.083, release=.101, pan=-.28),
            sound("pink_noise", .038, .094/ratio, 2.12, start=3.51, highpass=190,
                  highpass_end=80, lowpass=880, lowpass_end=309, resonance=.26,
                  attack=.059, release=.152, pan=.18),
            sound("white_noise", .026, .079, .4, start=2.54, highpass=2600, lowpass=6500,
                  lowpass_end=1700, attack=.069, release=.123, pan=.34),
            sound("keys", .051, .165, .81, start=.75, rate=.83*ratio, highpass=2100,
                  attack=.019, release=.047, pan=.18),
        ]
    return .654, [
        sound("door_knock", 0, .149, 1.31, start=.21, rate=.79*ratio, highpass=95),
        sound("door_latch", 0, .091, .85, start=.188, rate=.74*ratio, highpass=950),
        sound("wood_tap", .002, .107, .88, rate=.63*ratio, lowpass=5800),
        sound("footstep", .002, .135, 1.46, rate=.81*ratio, lowpass=1700, release=.093),
        sound("paper", .006, .167, 1.21, start=.508, rate=.81*ratio, highpass=700),
        sound("wood_creak", .017, .169, .85, start=.344, rate=.82*ratio, highpass=350),
        sound("pebble", .048, .161, .73, start=.064, rate=.74*ratio, release=.088, pan=.19),
        sound("keys", .093, .218, .59, start=1.377, rate=.76*ratio, highpass=2000,
              attack=.02, release=.082, pan=-.14),
        sound("thunder", 0, .129, .47, start=.466, lowpass=155, rate=1.31*ratio, release=.215),
    ]


def sci_fi(action, ratio):
    """A gated console, a scanning reader and a capacitive weapon."""
    def ping(at, hz, length, gain, pan=0):
        return tone("sine", at, hz*ratio, length, gain, attack=.0015, pan=pan)

    if action == "move":
        return .113, [
            ping(0, 1740, .042, .32), ping(.017, 2610, .036, .078),
            tone("noise", 0, 7800, .028, .48),
        ]
    if action == "confirm":
        return .316, [
            ping(0, 870, .049, .28), ping(.052, 1740, .112, .24),
            ping(.052, 2175, .096, .11), ping(.132, 3480, .068, .064, .28),
            tone("triangle", .005, 135*ratio, .127, .14, end_pitch=72*ratio),
            sound("switch_on", 0, .053, .32, highpass=1600),
        ]
    if action == "cancel":
        events = [sound("white_noise", .006, .129, .24, lowpass=5100, lowpass_end=570,
                        highpass=580, release=.102)]
        for t, freq in ((0, 708), (.096, 510)):
            events.extend([ping(t, freq, .071, .22), ping(t, freq*1.035, .07, .153),
                           ping(t, freq*3, .044, .048), tone("noise", t, 5400, .03, .18)])
        return .34, events
    if action == "pickup":
        events = [sound("white_noise", 0, .181, .39, start=.32, lowpass=800, lowpass_end=6700,
                        highpass=500, resonance=.41, attack=.135, release=.101),
                  sound("door_latch", 0, .137, .54, start=.187, rate=1.42, highpass=1600)]
        for i, hz in enumerate((580, 870, 1160, 1740)):
            events.append(ping(i*.047, hz, .043, .196, -.31+.2*i))
        return .74, events + [ping(.212, 1160, .236, .123), ping(.216, 1740, .19, .069),
                              ping(.247, 2320, .139, .04, .32), ping(.374, 1160, .18, .039, -.24)]
    if action == "attack":
        return .636, [
            sound("switch_on", 0, .054, .64, highpass=1150),
            tone("sine", .001, 408*ratio, .052, .21, end_pitch=1660*ratio, attack=.023),
            tone("triangle", .038, 2410*ratio, .144, .51, end_pitch=77*ratio),
            tone("sine", .038, 613*ratio, .156, .61, end_pitch=48*ratio),
            tone("noise", .035, 7800, .114, 1.01),
            tone("kick", .039, 50, .27, .32),
            tone("triangle", .124, 1420*ratio, .15, .127, end_pitch=66*ratio, pan=.39),
            tone("triangle", .216, 1100*ratio, .15, .069, end_pitch=60*ratio, pan=-.39),
            sound("white_noise", .036, .102, .76, highpass=900, lowpass=6600,
                  lowpass_end=540, resonance=.54, release=.161, pan=-.22),
        ]
    events = [tone("kick", 0, 50, .413, .72), tone("noise", 0, 6800, .121, .86),
              tone("sine", 0, 198*ratio, .26, .27, end_pitch=52*ratio),
              sound("glass", .004, .145, .71, rate=.97*ratio, highpass=820, release=.05),
              sound("keys", .004, .116, 1.04, start=.765, rate=.78*ratio, highpass=1400),
              sound("pink_noise", .014, .199, 1.28, start=.36, highpass=260,
                    lowpass=4410, lowpass_end=570, resonance=.22, release=.168)]
    # Falling fragments after the impact, with a brief loss of signal between them.
    for t, hz, gain in ((.033, 1980, .145), (.085, 1340, .16), (.167, 675, .134), (.278, 443, .095)):
        events += [ping(t, hz, .049, gain), tone("triangle", t, hz*.52, .075, gain*1.3),
                   tone("noise", t, 8000, .039, gain*2.05)]
    return .672, events


STYLES = {"cartoon": cartoon, "realistic": realistic, "sci-fi": sci_fi}

# Hand-balanced per action. Short, peaky contact recordings need more peak
# headroom than sustained tones at comparable perceived levels.
_PEAK_DB = {
    "cartoon": dict(move=-12.5, confirm=-9, cancel=-10.6, pickup=-6.5, attack=-4.9, hurt=-3),
    "realistic": dict(move=-5.6, confirm=-2.8, cancel=-3, pickup=-2.4, attack=-4, hurt=-5.3),
    "sci-fi": dict(move=-9.1, confirm=-11.6, cancel=-9.7, pickup=-7.8, attack=-3.6, hurt=-5.1),
}


def styled_sfx(action, style, seed):
    if not isinstance(style, str) or style not in STYLES:
        raise ValueError(f"Unknown SFX style. Choose from {', '.join(STYLES)}")
    if action not in ACTIONS:
        raise ValueError(f"SFX styles apply to {', '.join(ACTIONS)}")
    ratio = random.Random(seed).uniform(.965, 1.035)
    length, events = STYLES[style](action, ratio)
    room = {"cartoon": .066, "realistic": .116, "sci-fi": .18}[style]
    return dict(kind="sfx", seed=seed, length=length, events=events,
                room=room, reverb_seconds=max(.23, length*.83), peak_db=_PEAK_DB[style][action])
