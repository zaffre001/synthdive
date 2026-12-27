"""Orbit 7. One suit, two treatments. All times in seconds."""
from synthdive.sfx_styles import sound, tone

LOOKS = ("cartoon", "realistic")
DURATION = dict(move=.15, confirm=.36, cancel=.39, pickup=.82, attack=.79, hurt=.96)
# Separate pair trims for peaky mechanical sounds and sustained synth gestures.
PEAKS = dict(cartoon=(-11.5, -9.8, -10.6, -9.2, -6, -4.3), realistic=(-8.3, -8.2, -5.4, -6, -4.5, -4.6))
SCENE = [(.34, "move"), (.51, "move"), (.68, "move"), (1.06, "cancel"),
         (1.60, "move"), (1.92, "confirm"), (2.56, "pickup"),
         (3.76, "attack"), (4.15, "attack"), (4.68, "hurt"), (5.48, "attack")]
SECONDS = 6.6


def sweep(at, a, b, seconds, level, *, voice="sine", **kw):
    return tone(voice, at, a, seconds, level, end_pitch=b, **kw)


def signal(action):
    """The same HUD, scanner, firing pulse and shield telemetry in both builds."""
    if action == "move":
        return [tone("sine", .005, 1740, .044, .215), tone("sine", .014, 2610, .035, .058)]
    if action == "confirm":
        return [tone("sine", .004, 870, .052, .21), tone("sine", .072, 1740, .106, .21),
                tone("sine", .072, 2175, .071, .072)]
    if action == "cancel":
        return [tone("triangle", 0, 708, .055, .18), tone("sine", .091, 510, .074, .22)]
    if action == "pickup":
        return [tone("sine", .125+.051*i, hz, .045, .15, pan=-.18+.12*i)
                for i, hz in enumerate((580, 870, 1160, 1740))] + [
            tone("sine", .373, 1160, .147, .142), tone("sine", .373, 1740, .106, .068)]
    if action == "attack":
        return [sweep(0, 413, 1730, .061, .31, attack=.015),
                sweep(.043, 2320, 131, .125, .42, voice="triangle"),
                tone("kick", .044, 55, .264, .61)]
    if action == "hurt":
        return [tone("sine", t, p, .073, .256) for t, p in
                ((.111, 1980), (.194, 1340), (.326, 675), (.472, 443))]
    raise ValueError(action)


def cartoon(action):
    if action == "move":
        return [sweep(0, 525, 1540, .048, .339), tone("pluck", .003, 870, .068, .18),
                tone("hat", 0, 4500, .041, .39), tone("bell", .035, 1740, .087, .106)]
    if action == "confirm":
        return [sweep(0, 320, 868, .064, .36), sweep(.068, 688, 1770, .088, .23),
                tone("bell", .073, 870, .235, .205), tone("bell", .15, 2610, .15, .106, pan=.18)]
    if action == "cancel":
        return [sweep(0, 1350, 697, .076, .25), sweep(.081, 560, 118, .142, .52, voice="triangle"),
                sweep(.206, 121, 263, .066, .19), tone("pluck", .215, 245, .108, .21)]
    if action == "pickup":
        # A magnetic pull, a rubbery snap and a cascade of scan harmonics.
        events = [sweep(0, 112, 877, .147, .36, attack=.016),
                  sound("white_noise", 0, .088, .44, lowpass=500, lowpass_end=6390,
                        resonance=.62, attack=.049, release=.072),
                  tone("pluck", .106, 290, .143, .5),
                  sweep(.344, 611, 1160, .075, .24), tone("bell", .372, 1160, .4, .27)]
        for i, hz in enumerate((580, 870, 1160, 1740)):
            events += [tone("bell", .124+.051*i, hz, .179, .27),
                       tone("bell", .43+.048*i, hz*2, .185, .074, pan=(-1)**i*.4)]
        return events
    if action == "attack":
        # Energy bolt slings out of the barrel, leaving a shrinking afterimage.
        events = [sweep(0, 302, 940, .064, .27), sweep(.043, 1160, 54, .22, .69, voice="triangle"),
                  sweep(.043, 3480, 162, .22, .17),
                  sound("pink_noise", .036, .109, 1.12, lowpass=6780, lowpass_end=267,
                        resonance=.65, release=.128, highpass=100),
                  tone("noise", .042, 5500, .069, .52)]
        for t, p, g, pan in ((.174, 1240, .33, .29), (.289, 980, .15, -.36), (.39, 770, .065, .43)):
            events.append(sweep(t, p, p/7, .146, g, pan=pan))
        return events
    # A bubble compresses on contact, then springs back in narrowing arcs.
    events = [tone("kick", 0, 50, .355, .86), tone("snare", 0, 200, .114, .81),
              sound("glass", .001, .125, .83, start=.049, rate=1.27),
              sound("pink_noise", .005, .079, .85, lowpass=3920, lowpass_end=266,
                    resonance=.52, release=.128)]
    for i, (a, b) in enumerate(((290, 68), (75, 491), (489, 94), (92, 281), (278, 121), (123, 234))):
        events.append(sweep(.013+.079*i, a, b, .092, .69*.801**i, voice="triangle", attack=.01))
    events.extend([tone("triangle", .326, 696, .074, .108),
                   tone("triangle", .472, 456, .073, .128),
                   sweep(.553, 564, 148, .112, .111, pan=-.25)])
    return events


def realistic(action):
    if action == "move":
        return [sound("mouse", 0, .041, .85, rate=1.36, highpass=840),
                sound("key_press", 0, .038, .51, rate=1.18, lowpass=3200, decay=.019),
                tone("noise", 0, 5200, .034, .28)]
    if action == "confirm":
        return [sound("switch_on", 0, .101, .83, highpass=600),
                sound("key_press", 0, .074, .44, rate=.77, lowpass=2900),
                sound("door_latch", .063, .114, .8, start=.184, rate=1.21, highpass=330),
                sound("switch_off", .074, .09, .63),
                tone("triangle", .073, 870, .078, .142),
                tone("noise", .129, 7700, .07, .09)]
    if action == "cancel":
        return [sound("switch_off", 0, .072, .91, rate=.89),
                sound("tape_rewind", .002, .105, .57, start=.951, rate=1.44, reverse=True,
                      highpass=540, lowpass=5300, lowpass_end=1040, release=.105),
                sound("pen", .084, .108, 1.21, start=2.127, rate=.83),
                sound("door_latch", .089, .092, .58, start=.186, rate=.71, lowpass=1600)]
    if action == "pickup":
        return [sound("zipper", 0, .121, .32, start=.131, rate=1.29, highpass=275, lowpass=3900),
                sound("door_latch", .102, .183, .74, start=.182, rate=.82),
                sound("wood_tap", .108, .113, .58, rate=.61, lowpass=1700),
                sound("keys", .111, .136, .62, start=.774, rate=.8, highpass=1700),
                sound("tape_rewind", .096, .214, .38, start=.95, rate=1.16, lowpass=3970, release=.077),
                sound("switch_on", .354, .094, .82, rate=.86),
                sound("door_knock", .361, .175, .33, start=.21, rate=.72, lowpass=1700),
                sweep(.368, 184, 75, .11, .082),
                tone("sine", .38, 2318, .098, .053),
                sound("white_noise", .36, .068, .53, highpass=1900, lowpass=8900,
                      lowpass_end=1790, release=.224, pan=.21)]
    if action == "attack":
        return [sound("switch_on", 0, .068, .82),
                sound("door_latch", 0, .092, .92, start=.182, rate=1.33, highpass=480),
                sound("gunshot", .041, .173, .88, rate=.66, highpass=106, lowpass=5400, release=.36),
                sound("thunder", .04, .191, .89, start=.471, rate=1.23, lowpass=286, release=.33),
                sound("white_noise", .042, .076, 1.12, highpass=1130, lowpass=11700, lowpass_end=830,
                      resonance=.48, release=.179, pan=.1),
                sweep(.042, 525, 41, .133, .55, voice="bass"),
                sweep(.089, 1570, 223, .266, .132, voice="triangle", pan=.28),
                sweep(.129, 930, 196, .234, .079, pan=-.2),
                sound("white_noise", .104, .147, .65, start=.38, highpass=1350, lowpass=6200,
                      lowpass_end=1530, attack=.062, release=.265, pan=.16),
                sound("tape_rewind", .155, .15, .31, start=.742, rate=1.84, highpass=635, release=.12),
                sound("switch_off", .291, .091, .48, rate=.69, lowpass=2700, pan=-.18)]
    return [sound("door_knock", 0, .24, .95, start=.211, rate=.58),
            sound("footstep", 0, .175, 1.08, rate=.67, lowpass=1080, release=.14),
            sound("thunder", 0, .262, 1.33, start=.467, rate=.76, lowpass=240, release=.379),
            sound("glass", .001, .295, .92, start=.051, rate=.49, highpass=600),
            sound("pebble", .006, .194, .94, start=.086, rate=.69, pan=-.21),
            sound("pink_noise", .006, .194, 1.1, highpass=263, lowpass=8200,
                  lowpass_end=418, resonance=.34, release=.167),
            sweep(0, 129, 41, .251, .62, voice="bass"),
            tone("triangle", .326, 692, .068, .112),
            tone("triangle", .472, 458, .071, .125),
            sound("fire", .459, .162, .83, start=.43, highpass=1100, release=.165, pan=-.17),
            sound("keys", .07, .197, .72, start=.734, rate=.67, highpass=800, pan=.29),
            sound("fire", .04, .376, .51, start=1.99, highpass=1124, release=.244, pan=-.27),
            sound("white_noise", .184, .142, .54, start=.715, highpass=1630, lowpass=6850,
                  lowpass_end=1940, release=.31, pan=.31)]


def score(action, look):
    extra = {"cartoon": cartoon, "realistic": realistic}[look]
    i = list(DURATION).index(action)
    return dict(kind="sfx", seed=7, length=DURATION[action], peak_db=PEAKS[look][i],
                room=(.045, .065, .065, .15, .245, .19)[i], soft_clip=1.24,
                reverb_seconds=(.2, .28, .28, .56, .67, .78)[i],
                events=signal(action)+extra(action))


def cabin():
    """A single sound bed for the pressurised bay, shared by both sessions."""
    return dict(kind="sfx", seed=7, length=SECONDS, peak_db=-24, events=[
        sound("pink_noise", 0, 6.02, .75, lowpass=448, highpass=38, attack=.23,
              release=.58, swell=.29, swell_depth=.41, pan=-.24),
        sound("wind", 0, 5.96, .71, lowpass=1560, highpass=117, attack=.29, release=.61, pan=.27),
        sound("pink_noise", 0, 6, .24, lowpass=3700, highpass=965, attack=.21,
              start=.53, release=.58, swell=.24, swell_depth=.34, pan=.3),
        tone("pad", 0, 58, SECONDS, .106), tone("pad", 0, 117, SECONDS, .03),
        sound("tape_rewind", 1.92, .23, .14, start=.79, rate=.64, attack=.105, release=.337, pan=-.5),
    ])
