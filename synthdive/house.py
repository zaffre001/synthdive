"""Night Ferry's original synthesized one-shots. No samples or file I/O."""
from functools import cache

import numpy as np

from .audio import RATE

BPM = 128
BEAT = 60 / BPM
SWEEP = 16 * BEAT
HATS = {"tick": (.017, 7500), "open": (.093, 6400), "sand": (.035, 8300), "splash": (.49, 4900)}

# Published names also work directly as sampler IDs. The catalog is cheap to query.
PATCHES = {
    "house.anchor": dict(category="kick", seconds=.43, root="G1"),
    "house.deck": dict(category="kick", seconds=.43, root="G1"),
    "house.rubber": dict(category="bass", seconds=.78, root="A1"),
    "house.growl": dict(category="bass", seconds=.78, root="A1"),
    "house.spray": dict(category="fx", seconds=SWEEP, bpm=BPM),
    "house.foam": dict(category="fx", seconds=SWEEP, bpm=BPM),
    "house.lift": dict(category="fx", seconds=SWEEP, bpm=BPM, root="E3"),
    "house.dive": dict(category="fx", seconds=1.85),
    "house.suck": dict(category="fx", seconds=1.85),
    "house.hands": dict(category="drums", seconds=.48),
    "house.snare": dict(category="drums", seconds=.48),
    "house.block": dict(category="drums", seconds=.26),
    **{"house."+key: dict(category="drums", seconds=round(6*decay, 3)) for key, (decay, _) in HATS.items()},
    "house.horizon": dict(category="synth", seconds=1.55, root="A3"),
    "house.chirp": dict(category="synth", seconds=.71, root=330),
}


def _time(key):
    return np.arange(round(RATE * PATCHES["house."+key]["seconds"])) / RATE


def _phase(freq):
    return 2*np.pi*np.cumsum(freq)/RATE


def _filter(x, low, high):
    f = np.maximum(np.fft.rfftfreq(len(x), 1/RATE), .1)
    response = 1 / np.sqrt(1+(low/f)**6)
    response /= np.sqrt(1+(f/high)**6)
    return np.fft.irfft(np.fft.rfft(x)*response, n=len(x))


def _noise(rng, t, low, high):
    y = _filter(rng.standard_normal(len(t)), low, high)
    return y/np.sqrt(np.mean(y*y))


def _pcm(x, fade=.006):
    """Match the 24-bit one-shots decoded by the WAV sampler, including the end fade."""
    n = min(len(x)//3, round(RATE*fade))
    x = x.reshape(len(x), -1).copy()
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    x *= .95/np.max(np.abs(x))
    sound = np.rint(x*8388607).astype(np.float32)/256
    sound.setflags(write=False)
    return sound


def _drums(rng):
    # The lighter kick is filtered from the same attack and descending body.
    t = _time("anchor")
    f = 48.9 + 36*np.exp(-t/.033) + 113*np.exp(-t/.008) + 256*np.exp(-t/.0017)
    punch = np.sin(_phase(f*2.03))*np.exp(-t/.032)
    body = (np.sin(_phase(f))+.178*punch)*np.interp(
        t, [0, .008, .037, .087, .143, .193, .239, .308], [.85, 1, .84, .68, .37, .105, .018, 0])
    click = _noise(rng, t, 2900, 11900)*np.exp(-t/.0046)
    transient = np.sin(_phase(1340*np.exp(-t/.002)+390))*np.exp(-t/.005)
    kick = _filter(np.tanh(2.10*body+.67*click+.51*transient), 29, 17500)
    kick += .112*_noise(rng, t, 2100, 5500)*np.exp(-t/.013)
    drum = {"anchor": _pcm(kick), "deck": _pcm(_filter(kick, 98, 1380))}

    t = _time("hands")
    skin = np.sin(_phase(186+137*np.exp(-t/.018)))*np.exp(-t/.078)
    mid = _noise(rng, t, 730, 4350)
    clap = np.zeros_like(t)
    for dt, level, decay in [(0, .9, .005), (.009, .72, .0045), (.017, .87, .004), (.025, 1, .029)]:
        clap += level*np.exp(-np.maximum(t-dt, 0)/decay)*(t >= dt)

    def hand():
        hit = clap*(mid+.54*_noise(rng, t, 1200, 8300))
        room = _noise(rng, t, 900, 6200)*np.exp(-t/.095)
        return np.tanh(.53*hit+.19*skin+.173*room)

    drum["hands"] = _pcm(np.column_stack((hand(), hand())))
    snare = .51*skin+.14*np.sin(_phase(346+91*np.exp(-t/.01)))*np.exp(-t/.049)
    snare += .47*_noise(rng, t, 950, 9900)*np.exp(-t/.063)
    drum["snare"] = _pcm(np.tanh(snare*1.85))

    for key, (decay, highpass) in HATS.items():
        t = _time(key)
        ring = sum(np.sin(2*np.pi*t*i+np.sin(2*np.pi*t*151)*.6)
                   for i in (6533, 7281, 8537, 9751, 11045, 12253))/5
        metal = _noise(rng, t, highpass, 15600)
        sides = []
        for _ in range(2):
            x = .53*metal+.65*_noise(rng, t, highpass, 17200)+ring
            if key == "sand":
                x *= np.minimum(1, t/.013)*(1+.45*np.sin(2*np.pi*37*t))
            sides.append(np.tanh(.92*x)*np.exp(-t/decay))
        drum[key] = _pcm(np.column_stack(sides))

    t = _time("block")
    rim = (.58*_noise(rng, t, 1250, 5300)*np.exp(-t/.010)
           + .8*np.sin(_phase(710+140*np.exp(-t/.005)))*np.exp(-t/.024)
           + .36*np.sin(2*np.pi*1331*t)*np.exp(-t/.061))
    drum["block"] = _pcm(np.tanh(rim))
    return drum


@cache
def _basses():
    # Both layers track the same A1 note. Keep the sub centered.
    t = _time("rubber")
    phase = _phase(55*(1+.15*np.exp(-t/.012)))
    env = np.interp(t, [0, .003, .017, .12, .38, .65, .78], [0, .93, 1, .85, .6, .32, 0])
    sub = (np.sin(phase)+.261*np.sin(2*phase+.25)-.114*np.sin(3*phase)+.062*np.sin(4*phase))
    index = 2.53*np.exp(-t/.064)+.39+.13*np.sin(2*np.pi*4*t)

    def fm(detune):
        a = phase*2*detune
        y = np.sin(a-index*np.sin(2*a))+.55*np.sin(a*1.501+index*np.cos(a*2.5))
        y += .71*np.sin(a+.4*np.cos(a)+.94*np.sin(a*1.5))
        return _filter(np.tanh(y*1.35), 116, 5650)*np.exp(-t/.222)

    centre = .72*fm(1)
    growl = np.column_stack((centre+.55*fm(.987), centre+.55*fm(1.013)))
    return {"rubber": _pcm(np.tanh(1.35*sub)*env), "growl": _pcm(growl)}


@cache
def _leads():
    t = _time("horizon")
    phase = 2*np.pi*220*np.cumsum(1-.066*np.exp(-t/.021))/RATE

    def saw(q):
        return sum(np.sin(h*q)/h**.95 for h in range(1, 45))

    centre = saw(phase)

    def stack(d):
        return np.tanh(.52*(centre+1.05*saw(phase*(1+d*.0065)+.35*d)
                            +.84*saw(phase*(1-d*.0098)+2.1)+.89*saw(phase*(1+d*.0158)+3.6)))

    env = np.interp(t, [0, .005, .043, .18, .68, 1.55], [0, 1, .86, .66, .53, .28])
    horizon = np.column_stack((stack(-1), stack(1)))*env[:, None]
    t = _time("chirp")
    phase = 2*np.pi*np.cumsum(330*(1+.24*np.exp(-t/.021)))/RATE

    def chirp(d):
        p = phase*d
        x = np.tanh(1.55*np.sin(p+(2.15*np.exp(-t/.052)+.43)*np.sin(2*p))+.27*np.sin(3*p))
        return _filter(x*np.exp(-t/.128), 170, 5200)

    return {"horizon": _pcm(horizon), "chirp": _pcm(np.column_stack((chirp(.997), chirp(1.003))))}


@cache
def _rhythm():
    # Preserve the session's noise stream without consuming the score's random seed.
    rng = np.random.default_rng(8240)
    kit = _drums(rng)
    t = _time("spray")
    u = t/t[-1]

    def wash():
        low = _noise(rng, t, 380, 1750)
        high = _noise(rng, t, 2400, 13500)
        return (low*.36*(1-u)+high*u**1.5)*u**1.55*(1-.35*np.cos(2*np.pi*t/BEAT))

    up = np.column_stack((wash(), wash()))
    kit["spray"] = _pcm(up, .051)
    kit["foam"] = _pcm(up[::-1]*np.exp(-t[:, None]/1.84), .06)
    phase = _phase(440*2**(-17/12)*np.exp2(2*u**1.35))
    rise = np.column_stack((np.sin(phase*1.01)+np.sin(phase*2.005),
                            np.sin(phase*.99)+np.sin(phase*2.015)))
    ring = (.71-.29*np.cos(2*np.pi*t/BEAT*2))*(.36+.64*u)*np.minimum(t, 1)
    kit["lift"] = _pcm(np.tanh(rise*.8)*ring[:, None], .035)
    t = _time("dive")
    kit["dive"] = _pcm(np.sin(_phase(32+76*np.exp(-t/.153)))*np.exp(-t/.53))
    reverse = np.column_stack((_noise(rng, t, 1800, 9900), _noise(rng, t, 1800, 9900)))
    kit["suck"] = _pcm(reverse*np.exp((t[:, None]-t[-1])/.155))
    return kit


def patch(name):
    category = PATCHES[name]["category"]
    bank = _basses if category == "bass" else _leads if category == "synth" else _rhythm
    return bank()[name.removeprefix("house.")]
