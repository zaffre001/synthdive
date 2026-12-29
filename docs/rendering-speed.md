[English](rendering-speed.en.md) · **한국어**

# 렌더링 속도 가이드

엔진이나 예제 스크립트에 필터, 마스터링, 이펙트를 넣거나 렌더링을 빠르게 고칠 때 읽는다. 곡만 쓸 때는 필요 없다.

## 새로 짜기 전에 엔진의 함수를 쓴다

| 할 일 | 쓸 함수 | 알아 둘 점 |
| --- | --- | --- |
| EQ, 로우패스, 하이패스, 마스터링 | `audio.equalize(sound, curve)` | `curve`는 주파수(Hz) 배열을 받아 배율을 돌려주는 함수다. `sound`는 (샘플, 채널) 배열이고 양 끝이 이어진 루프로 처리한다. |
| 앰프, 캐비닛처럼 커널을 입히는 처리 | `audio.convolve(x, kernel, mode)` | 1차원 신호용이다. `np.convolve`와 반올림 오차 안에서 같고, 24탭부터 빠르다. |
| FFT 길이 정하기 | `audio.fast_len(n)` | 뒤에 무음을 붙여도 되는 신호에만 쓴다. |
| 녹음 읽기 | `instruments.sample(voice, name)` | 여러 음이 같은 배열을 함께 쓴다. 고치려면 먼저 복사한다. |
| 계산한 소리 재사용 | `audio.Memo` | `get`은 복사본을, `share`는 읽기 전용으로 쓸 원본을 준다. |

## 루프 전체를 직접 FFT하지 않는다

루프의 샘플 수는 템포가 정하므로 큰 소수가 섞이기 쉽다. 《검은 성문》 루프는 4,743,529샘플(7 × 677,647)이고, FFT 왕복에 CPU 시간 1.06초가 걸렸다. 조금 더 긴 4,782,969샘플은 0.14초였다. 그렇다고 루프에 무음을 붙이면 이음매가 생긴다. `equalize`는 이음매를 지키면서 빠른 길이로 계산한다.

```python
import numpy as np
from synthdive.audio import RATE, equalize

def tone(freq):
    freq = np.maximum(1, freq)
    return 10**(2.4*np.exp(-.5*(np.log2(freq/68)/.62)**2)/20)

def master(x, loop):
    # 한 번만 재생하는 곡은 끝이 처음으로 넘어오지 않게 무음을 붙였다가 자른다.
    y = x if loop else np.pad(x, ((0, RATE), (0, 0)))
    return equalize(y, tone)[:len(x)]
```

- 위상을 바꾸지 않는 실수 곡선만 받는다.
- 16초 이상이고 길이가 FFT에 불리한 소리는 필터 응답을 앞뒤 4초까지만 쓴다. 매우 좁은 벨이나 아주 낮은 주파수의 가파른 컷처럼 응답이 긴 곡선은 전체 FFT 결과와 비교한다.
- 스테레오 폭을 주파수마다 바꿀 때는 [검은 성문의 `master`](../examples/choir/render_battle.py)처럼 미드와 사이드에 다른 곡선을 쓴다.

## 스레드 수가 달라도 같은 결과를 지킨다

음표는 여러 스레드에서 렌더링하고 악보 순서대로 믹스에 더한다. [engine.py](../synthdive/engine.py)의 `mix_project`에 새 주법이나 악기를 넣을 때 다음을 지킨다.

1. 라운드 로빈 번호, 난수처럼 순서에 따라 달라지는 값은 스레드에 넘기기 **전에** 악보 순서대로 정한다. `picking.reserve`가 그 예다.
2. 스레드에 넘긴 함수에서 `takes`나 공용 난수 생성기를 바꾸지 않는다.
3. 믹스에는 `Band`를 통해서만 더한다. 부동소수점 합은 더하는 순서에 따라 달라진다.
4. 공용 캐시는 `Memo`를 쓴다. 열린 `.npz`는 파일 위치가 하나뿐이라 여러 스레드가 동시에 읽으면 안 된다. `sample`은 잠금을 걸고 읽는다.

스레드를 늘리면 메모리도 늘어난다. 이펙트 버스를 한 번에 두 개만 처리하는 것도 이 때문이다.

## 고친 뒤 확인한다

1. **전체 테스트**를 돌린다: `python3 -m unittest discover -s tests`
2. **고치기 전 코드와 WAV를 비교한다.** 고친 경로를 지나는 곡과 지나지 않는 곡을 모두 렌더링한다. 스템을 쓰는 스크립트는 합친 믹스와 스템을 모두 본다.
3. **스레드 1개와 4개의 결과가 같은지** `SYNTHDIVE_WORKERS=1`과 `4`로 확인한다.
4. **메모리 최대 사용량**도 잰다.

```python
import wave
import numpy as np

def pcm(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(int)

before, after = pcm("before.wav"), pcm("after.wav")
change = after-before  # 길이가 다르면 여기서 오류가 난다.
print(f"달라진 샘플 {np.count_nonzero(change)}/{len(change)}, 최대 {abs(change).max()}단계")
```

결과가 완전히 같지 않으면 달라진 곡, 샘플 비율, 최대 차이를 사용자에게 알린다. 16비트 1단계를 넘는 차이가 나오면 원인을 찾는다. 숫자로만 비교했다면 들어 보지 않았다고 밝힌다.

### 시간을 재는 법

- 먼저 단계별로 재서 느린 곳을 찾는다. 믹스가 빨라져도 마스터링과 압축이 남으면 전체 시간은 그만큼 줄지 않는다.
- 이전 코드와 새 코드를 번갈아 여러 번 돌리고 가장 빠른 값을 비교한다. 다른 작업으로 PC가 바쁘면 경과 시간이 크게 흔들리므로 CPU 시간도 함께 적는다.
- 믹스 한 번, 예제 전체 빌드, 에이전트가 곡을 쓰는 시간을 구분해서 말한다.

## 그대로 두는 것

- **ZIP 압축:** WAV는 잘 줄지 않는다. 《검은 성문》 WAV 7개는 134MB에서 107MB가 되고 약 3초가 걸린다. 압축 단계를 5에서 1로 낮춰도 0.6초만 줄어든다. 배포 묶음을 만들 때만 드는 시간이므로 그대로 둔다.
