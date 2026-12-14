"""Synthesize the three Frontier vocalizations with no sample dependencies."""
from array import array
from math import exp, sin, tau, tanh
from pathlib import Path
from random import Random
import sys
import wave

RATE = 48000
OUT = Path(__file__).resolve().parents[2] / "ArtSource/Fauna/Frontier/Calls"


def rise(t):
    x = min(max(t, 0.), 1.)
    return x*x*(3-2*x)


def beast(t, phase, rasp, roar):
    # A short larynx pulse drives two broad throat resonances over a subharmonic.
    if roar:
        pitch = 62 + 39*rise(t/.18) - 52*rise((t-.22)/.96) + 10*sin(9*t)
        swell = .77+.23*sin(5*t+.4)
        formant = 415-125*t
    else:
        pitch = 44+17*rise(t/.58)-12*rise((t-.86)/.64)+3*sin(13*t)
        swell = (.46+.54*rise(t/.96))*(.84+.16*sin(13*t))
        formant = 219+38*sin(5*t)
    pitch *= 1+.052*sin(176*t)+.029*sin(93*t)+.075*rasp
    phase += tau*pitch/RATE
    body = .46*sin(.5*phase)+sin(phase)+.59*sin(2*phase+.36)
    for k in range(3,14):
        hz = k*pitch
        amp = .39*exp(-((hz-formant)/126)**2)+.14*exp(-((hz-724)/200)**2)
        body += amp*sin(k*phase+.15*k)
    breath = .91 if roar else .46
    pulse = .8+.13*sin(phase*.5+.2)+.07*sin(t*154)
    sample = tanh(.82*body+breath*rasp)*pulse*swell
    return phase, sample


def call(name, duration):
    rng = Random(2047)
    voice = []
    phase = low = mid = hiss = 0.
    whale = name == "VeilHum"
    roar = name == "MawRoar"
    for i in range(round(duration*RATE)):
        t = i/RATE
        noise = rng.uniform(-1,1)
        low += .026*(noise-low)
        mid += .117*(noise-mid)
        hiss += .24*(noise-hiss)
        rasp = 1.62*(mid-low)+.35*(hiss-mid)
        if whale:
            # Inharmonic pairs drift together at the crest and separate on descent.
            pitch = 96+63*rise(t/.71)-78*rise((t-.75)/1.04)+1.8*sin(t*21)
            phase += tau*pitch/RATE
            sample = (.38*sin(phase/2)+.69*sin(phase)+.30*sin(phase*2+.8)
                      +.16*sin(phase*2.016)+.17*sin(phase*3+.47)
                      +.08*sin(phase*3.997)+.05*sin(phase*5.032)+.1*low)
            sample *= rise(t/.4)*rise((duration-t)/.66)
        else:
            phase,sample = beast(t, phase, rasp, roar)
            sample *= rise(t/(.101 if roar else .25))*rise((duration-t)/.34)
        voice.append(sample)
    if not whale:
        # Loose scutes knock in irregular clusters as the chest expands.
        for j in range(10 if roar else 18):
            start = int((.065+j*(.087 if roar else .068)+rng.uniform(0,.044))*RATE)
            f = rng.uniform(130,231)
            strength = rng.uniform(.11,.27) if not roar else rng.uniform(.07,.15)
            for i in range(min(int(.24*RATE),len(voice)-start)):
                t = i/RATE
                p = tau*f*t
                voice[start+i] += strength*rise(t/.005)*exp(-21*t)*(
                    sin(p)+.64*sin(1.57*p)+.35*sin(3.41*p)+.23*sin(5.1*p))
    # Short rock-wall reflections, DC blocking, and a low-pass before normalization.
    echoes = [(int(dt*RATE),gain) for dt,gain in
              ([(.092,.25),(.173,.18),(.321,.12)] if whale else [(.046,.18),(.098,.12),(.165,.07)])]
    smooth = bias = 0.
    result = []
    for i,value in enumerate(voice):
        value += sum(voice[i-offset]*gain for offset,gain in echoes if i>=offset)
        smooth += .20*(value-smooth)
        bias += .00135*(smooth-bias)
        result.append((smooth-bias)*rise(i/1400)*rise((len(voice)-1-i)/5100))
    peak = max(map(abs,result))
    gain = (0.81 if roar else .65 if whale else .68)*32767/peak
    pcm = array("h",(round(x*gain) for x in result))
    if sys.byteorder != "little":
        pcm.byteswap()
    path = OUT / f"S_{name}.wav"
    with wave.open(str(path),"wb") as dest:
        dest.setparams((1,2,RATE,len(result),"NONE","not compressed"))
        dest.writeframes(pcm.tobytes())
    print(path.name,len(result),"frames")


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    for args in (("MawWarn",1.6),("MawRoar",1.4),("VeilHum",1.9)):
        call(*args)
