**English** · [한국어](rendering-speed.md)

# Rendering speed guide

Read this when you add filters, mastering or effects to the engine or an example script, or change code to make rendering faster. You do not need it just to write music.

## Use the engine's functions before writing your own

| Task | Function to use | Things to know |
| --- | --- | --- |
| EQ, lowpass, highpass, mastering | `audio.equalize(sound, curve)` | `curve` is a function that takes an array of frequencies (Hz) and returns multipliers. `sound` is an array of (samples, channels), processed as a loop whose two ends join. |
| Applying a kernel, such as an amp or cabinet | `audio.convolve(x, kernel, mode)` | For one-dimensional signals. Equal to `np.convolve` within rounding error, and faster from 24 taps up. |
| Choosing an FFT length | `audio.fast_len(n)` | Use it only for signals that can have silence added at the end. |
| Reading a recording | `instruments.sample(voice, name)` | Several notes share the same array. Copy it before you change it. |
| Reusing a computed sound | `audio.Memo` | `get` gives a copy, `share` gives the original for reading only. |

## Do not run your own FFT over a whole loop

The tempo sets the number of samples in a loop, so a large prime factor turns up easily. The loop of The Black Gate is 4,743,529 samples (7 × 677,647), and an FFT round trip took 1.06 s of CPU time. The slightly longer 4,782,969 samples took 0.14 s. Padding a loop with silence, however, makes a seam. `equalize` computes at a fast length while keeping the seam intact.

```python
import numpy as np
from synthdive.audio import RATE, equalize

def tone(freq):
    freq = np.maximum(1, freq)
    return 10**(2.4*np.exp(-.5*(np.log2(freq/68)/.62)**2)/20)

def master(x, loop):
    # For a piece played once, pad with silence and cut it off so the end does not wrap to the start.
    y = x if loop else np.pad(x, ((0, RATE), (0, 0)))
    return equalize(y, tone)[:len(x)]
```

- It accepts only real curves that do not change the phase.
- For sounds of 16 seconds or more whose length is bad for the FFT, the filter response is used only up to 4 seconds before and after. For curves with a long response, such as a very narrow bell or a steep cut at a very low frequency, compare with the result of a full FFT.
- To change the stereo width by frequency, use different curves for mid and side, as in [`master` of The Black Gate](../examples/choir/render_battle.py).

## Keep the result the same for any number of threads

Notes are rendered in several threads and added to the mix in score order. When you add a new articulation or instrument to `mix_project` in [engine.py](../synthdive/engine.py), keep to the following.

1. Values that depend on order, such as round-robin numbers and random numbers, are decided in score order **before** they are handed to the threads. `picking.reserve` is an example.
2. Do not change `takes` or a shared random generator in a function handed to a thread.
3. Add to the mix only through `Band`. A floating-point sum depends on the order of adding.
4. Use `Memo` for a shared cache. An open `.npz` has only one file position, so several threads must not read it at the same time. `sample` reads it under a lock.

More threads also use more memory. That is why only two effect buses are processed at a time.

## Check after changing

1. Run **all the tests**: `python3 -m unittest discover -s tests`
2. **Compare the WAVs with the code before the change.** Render both pieces that go through the changed path and pieces that do not. For scripts that write stems, look at both the summed mix and the stems.
3. Check **that 1 thread and 4 threads give the same result** with `SYNTHDIVE_WORKERS=1` and `4`.
4. Measure the **peak memory use** too.

```python
import wave
import numpy as np

def pcm(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(int)

before, after = pcm("before.wav"), pcm("after.wav")
change = after-before  # An error here means the lengths differ.
print(f"Changed samples {np.count_nonzero(change)}/{len(change)}, at most {abs(change).max()} steps")
```

If the result is not exactly the same, tell the user which pieces changed, the share of samples and the largest difference. If a difference is larger than one 16-bit step, find the cause. If you compared only by numbers, say that you did not listen.

### How to measure time

- Measure step by step first to find the slow part. Even if the mix gets faster, the total time does not drop by as much while mastering and compression remain.
- Run the old and new code alternately several times and compare the fastest values. If the computer is busy with other work, the elapsed time varies a lot, so write down the CPU time too.
- Say which one you mean: one mix, a full build of an example, or the time an agent takes to write a piece.

## What to leave alone

- **ZIP compression:** WAVs do not shrink well. The 7 WAVs of The Black Gate go from 134MB to 107MB in about 3 seconds. Lowering the compression level from 5 to 1 saves only 0.6 s. It costs time only when a bundle is made for distribution, so leave it as it is.
