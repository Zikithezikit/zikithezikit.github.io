---
title: "Radar Guns: Speed from a Frequency Shift"
author: yoav
description: "A radar gun reads speed from the frequency shift of a microwave echo. At 24.150 GHz and 100 km/h the shift is 4,475 Hz, one beat for every 6.2 mm of road, and a 20 degree angle makes the gun read 6% low."
date: 2026-02-11 12:00:00 +0200
lang: en
categories: [physics, radar]
tags: [radar, doppler-effect, speed-gun, physics, python]
pin: false
math: true
mermaid: false
media_subpath: /assets/images/2026-02-11-radar-guns-wave-compression/
image:
  path: cover.jpg
  alt: "Long-exposure photo of a road at dusk near Paris: car lights drawn out into white and orange streaks, with the Eiffel Tower lit in the distance"
---

## 01. The question

A radar speed gun does not see the car move. It sends out a microwave beam, receives the echo from the car, and gets the speed from the frequency of the echo alone. How does a frequency become a speed?

In the United States the FCC allows speed radar in three bands [\[1\]](#ref-1):

| Band | Frequency |
|---|---:|
| X | 10.525 GHz |
| K | 24.150 GHz |
| Ka | 33.4 to 36 GHz |

The examples below use the K band, 24.150 GHz.

## 02. How big is the shift?

A car driving toward the gun meets the waves faster than they were sent, so it sees a higher frequency. The car then reflects those waves. To the gun the car is a moving source, so the frequency rises a second time. A car driving away lowers the frequency instead [\[2\]](#ref-2).

For a perfect reflector moving at speed $$v$$ the echo has frequency $$f_0 (c+v)/(c-v)$$ [\[3\]](#ref-3). Cars are slow compared with light, $$v \ll c$$, and the shift becomes

$$
\Delta f = \frac{2\,v\,f_0}{c}
$$

where $$f_0$$ is the frequency the gun sends, $$c$$ is the speed of light and $$\Delta f$$ is the shift. The 2 is the two legs: the wave is shifted once on the way to the car and once on the way back.

## 03. One case by hand

Take a car driving straight at a K band gun at 100 km/h. That car is made up for the example. Its speed is $$100 / 3.6 = 27.778$$ m/s, and $$c = 299{,}792{,}458$$ m/s [\[4\]](#ref-4).

$$
\Delta f = \frac{2 \times 27.778 \times 24.150 \times 10^{9}}{299{,}792{,}458} = 4{,}475\ \text{Hz}
$$

Each leg adds about 2,238 Hz. The carrier is 24,150,000,000 Hz, so the shift is $$1.85 \times 10^{-7}$$ of it. The exact formula from section 02 gives the same 4,475 Hz. The two forms differ by a relative $$9.3 \times 10^{-8}$$, which is about $$v/c$$.

The same car in the other bands, computed with the same formula:

| Band | $$f_0$$ (GHz) | Shift at 100 km/h (Hz) | Hz per km/h | Hz per mph |
|---|---:|---:|---:|---:|
| X | 10.525 | 1,950 | 19.5 | 31.4 |
| K | 24.150 | 4,475 | 44.8 | 72.0 |
| Ka, low end | 33.4 | 6,189 | 61.9 | 99.6 |
| Ka, high end | 36.0 | 6,671 | 66.7 | 107.4 |

A police training plan lists 31.4 Hz per mph for X band, 72 for K band and 103 for Ka band [\[1\]](#ref-1). The first two match the formula. The Ka figure of 103 lies between the two ends of the Ka band. The plan does not say which Ka frequency it used.

> All Hz values are computed with the formula and rounded to whole hertz, except the per km/h and per mph columns. They are not measurements of a real gun.
{: .prompt-info }

## 04. The same shift, counted in wavelengths

The wavelength of the K band signal is $$\lambda = c / f_0 = 12.414$$ mm. When the car comes half a wavelength closer, 6.207 mm, the round trip gets one full wavelength shorter. The echo then arrives one full cycle ahead of where it was against the wave the gun is sending. So the gun gains one cycle for every 6.207 mm the car travels.

At 27.778 m/s the car covers $$27.778 / 0.006207 = 4{,}475$$ half wavelengths a second. That is the 4,475 Hz of section 03, and it is the same formula written another way:

$$
\Delta f = \frac{v}{\lambda / 2} = \frac{2\,v\,f_0}{c}
$$

Counted this way the gun is a ruler. Each cycle of the shift is 6.207 mm of road, and one metre of travel is 161.1 cycles. This is my arithmetic from the formula in section 02.

## 05. How does the gun turn a shift into a speed?

The gun mixes the echo with a small part of the signal it is sending. The mix beats at the difference of the two frequencies, which is $$\Delta f$$. A digital counter counts the cycles of that beat over a fixed time, and the display shows the speed [\[2\]](#ref-2).

Mixing is a multiplication. For two cosines:

$$
\cos a \,\cos b = \tfrac{1}{2}\cos(a-b) + \tfrac{1}{2}\cos(a+b)
$$

Let $$a$$ be the echo and $$b$$ the sent wave. The product holds two frequencies: the difference, $$\Delta f$$, and the sum, $$2 f_0 + \Delta f$$. For the example they are 4,475 Hz and 48,300,004,475 Hz. A low-pass filter removes the fast one, and the beat is left. The identity is school trigonometry. Applying it to the gun is my working, not the circuit of a specific model.

A laptop cannot sample 24.150 GHz, so I ran a scale model. The carrier is 200 kHz and the echo is 4,475 Hz above it. The carrier is made up. The shift is the real one from section 03.

```python
import numpy as np

rate, gate = 2_000_000, 0.05                   # samples a second, seconds the gun listens
t = np.arange(int(rate * gate)) / rate
sent = np.cos(2 * np.pi * 200_000 * t)         # the scale-model carrier
echo = 0.2 * np.cos(2 * np.pi * 204_475 * t)   # weaker, and 4,475 Hz higher
beat = np.convolve(sent * echo, np.ones(10) / 10, "same")   # low-pass: average over one carrier period
cycles = int(np.sum((beat[:-1] < 0) & (beat[1:] >= 0)))     # count the rising zero crossings
hz = cycles / gate
print(cycles, hz, round(hz * 299_792_458 / (2 * 24.150e9) * 3.6, 2))
```

It prints the cycles counted, the beat in hertz and the speed in km/h:

```text
223 4460.0 99.66
```

![One millisecond of a simulated mixer output: a fast oscillation whose centre line rises and falls about 4.5 times, and that centre line drawn on top as a smooth wave, the beat](beat.png){: w="1200" h="660" .shadow }
_My simulation, a scale model with a 200 kHz carrier. Not a recording of a real gun._

The model counts 223 cycles in 50 ms. That is 4,460 Hz and 99.66 km/h. The missing 0.34 km/h comes from the counting, and section 06 works it out.

Radar units also have an audio output that lets the operator hear the Doppler signal. A higher pitch means a faster target [\[1\]](#ref-1). In K band, 50 km/h is a tone of 2,238 Hz, 100 km/h is 4,475 Hz and 150 km/h is 6,713 Hz. Those are formula values.

The gun knows its own $$f_0$$, so it only has to solve the formula for $$v$$:

$$
v = \frac{c\,\Delta f}{2\,f_0}
$$

For the example, $$\Delta f = 4{,}475$$ Hz gives back 100.000 km/h. Speed is directly proportional to the shift [\[2\]](#ref-2), so 2,238 Hz would read 50 km/h.

## 06. How long does the gun have to listen?

A counter counts whole cycles. In a window of $$T$$ seconds, a beat of $$\Delta f$$ gives $$\Delta f \cdot T$$ cycles, and the counter sees the whole number just below or just above that. One count is worth $$1/T$$ Hz.

Take a window of 50 ms. The length is made up. I do not have the figure for a real gun.

- 4,475 Hz × 0.05 s is 223.77 cycles. The counter reads 223 or 224.
- 223 / 0.05 is 4,460 Hz, which is 99.66 km/h. 224 gives 4,480 Hz, which is 100.10 km/h.
- One count is 20 Hz. In K band that is 0.45 km/h.

A shorter window is faster and coarser:

| Window | Cycles | One count (Hz) | One count (km/h) | Car travel (m) |
|---:|---:|---:|---:|---:|
| 10 ms | 44.8 | 100.0 | 2.23 | 0.28 |
| 22.3 ms | 99.8 | 44.8 | 1.00 | 0.62 |
| 50 ms | 223.8 | 20.0 | 0.45 | 1.39 |
| 250 ms | 1,118.8 | 4.0 | 0.09 | 6.94 |

_My arithmetic for K band, from the 44.8 Hz per km/h of section 03. Cycles and car travel are for 100 km/h, within one window._

For one count to be worth 1 km/h, the window must be at least 1 / 44.8 s, which is 22.3 ms. In X band each km/h is only 19.5 Hz, and the same resolution takes 51.3 ms. A higher band buys a faster reading.

This is the floor set by counting, not the accuracy of a real gun. Wikipedia gives a typical manufacturer margin of ±1 to ±2 mph [\[2\]](#ref-2).

## 07. What does an angle do?

The gun senses only the part of the car's motion that points along the line between them [\[2\]](#ref-2). A car that drives past at an angle $$\theta$$ to that line has a speed along it of $$v \cos\theta$$, and the shift becomes

$$
\Delta f = \frac{2\,v\cos\theta\,f_0}{c}
$$

The gun does not know $$\theta$$, so it reads $$v \cos\theta$$ as the speed. The reading is always at or below the true speed. For the same K band car at 100 km/h:

| Angle | $$\cos\theta$$ | Shift (Hz) | Reading (km/h) | Low by (km/h) |
|---:|---:|---:|---:|---:|
| 0° | 1.0000 | 4,475 | 100.0 | 0.0 |
| 5° | 0.9962 | 4,458 | 99.6 | 0.4 |
| 10° | 0.9848 | 4,407 | 98.5 | 1.5 |
| 20° | 0.9397 | 4,205 | 94.0 | 6.0 |
| 30° | 0.8660 | 3,876 | 86.6 | 13.4 |
| 45° | 0.7071 | 3,165 | 70.7 | 29.3 |
| 60° | 0.5000 | 2,238 | 50.0 | 50.0 |

![Curve of the gun's reading against the angle for a car at 100 km/h: 100.0 at 0 degrees, 99.6 at 5, 98.5 at 10, 94.0 at 20, 86.6 at 30, 70.7 at 45 and 50.0 at 60](angle.png){: w="1200" h="750" .shadow }
_The table as a curve. Formula values, not measurements of a real gun._

Take a gun 5 m beside the lane aimed at a car 30 m down the road. Both distances are made up. The angle is $$\arctan(5/30) = 9.5°$$, $$\cos\theta = 0.9864$$, and the gun reads 98.6 km/h for a car doing 100.

For a stationary gun the error always favors the driver, which is why training plans tell the operator to stand close to the road and aim straight along it [\[1\]](#ref-1). The angle also changes as the car gets closer, so the reading can fall as the car approaches [\[1\]](#ref-1).

## 08. How wide is the beam?

The gun does not pick out one car. Its antenna sends a cone, and the training plan puts the beam width between 9 and 18 degrees [\[1\]](#ref-1). A cone of angle $$\theta$$ has this width at distance $$d$$:

$$
w = 2\,d\,\tan\frac{\theta}{2}
$$

| Beam angle | Distance | Width, formula | Width, training plan | Width in metres |
|---:|---:|---:|---:|---:|
| 18° | 250 ft | 79 ft | 80 ft | 24 m |
| 18° | 500 ft | 158 ft | 160 ft | 48 m |
| 18° | 1,000 ft | 317 ft | 320 ft | 97 m |
| 11.5° | 250 ft | 50 ft | 50 ft | 15 m |
| 11.5° | 500 ft | 101 ft | 100 ft | 31 m |
| 11.5° | 1,000 ft | 201 ft | 200 ft | 61 m |

_The plan's widths are from [\[1\]](#ref-1). The formula columns are my calculation._

The plan's figures match the formula to within 3 ft. At 250 ft, which is 76 m, an 18° beam is already 24 m wide. The plan says radar devices are not lane selective, and that the unit displays the strongest signal it receives [\[1\]](#ref-1). The strongest echo is not always the nearest car. A large truck reflects more than a passenger car [\[1\]](#ref-1).

A continuous-wave gun also gets no distance. It can be aimed at a vehicle 100 yards away and report a second vehicle a mile down a straight road [\[2\]](#ref-2). So the operator has to estimate the speed by eye first, and the reading only confirms it [\[1\]](#ref-1).

## 09. What changes when the gun is moving?

A gun in a moving patrol car measures the speed between the two vehicles, not the target's speed on the road [\[2\]](#ref-2). Moving radar solves this with two echoes [\[1\]](#ref-1):

- The low Doppler beam strikes the road just ahead of the patrol car and gives the patrol car's own speed.
- The high Doppler beam strikes the target and gives the closing speed.

The unit subtracts: closing speed minus patrol speed is target speed [\[1\]](#ref-1).

Take a patrol car at 90 km/h and an oncoming car at 100 km/h. Both are made up. In K band:

| Echo | Speed it carries | Shift (Hz) |
|---|---:|---:|
| High Doppler, from the target | 190 km/h | 8,503 |
| Low Doppler, from the road | 90 km/h | 4,028 |
| Difference | 100 km/h | 4,475 |

Here the angle can work against the driver. Say the low Doppler echo comes from an object 10° off the direction of travel. The patrol speed then reads $$90 \cos 10° = 88.6$$ km/h, and the subtraction gives $$190 - 88.6 = 101.4$$ km/h. That is 1.4 km/h too high.

The plan names this case: a patrol speed that is computed too low produces a target speed that is too high [\[1\]](#ref-1). Its rule is to compare the patrol speed on the radar with the calibrated speedometer at the instant of the violation. If they differ by more than 1 mph, the operator takes no action [\[1\]](#ref-1).

## 10. How is a gun checked?

With a tuning fork [\[1\]](#ref-1). The operator strikes the fork and holds it 1 to 2 inches in front of the antenna, so that it vibrates toward and away from it. The unit shows a speed. If the speed is more than 1 mph from the speed of the fork, the unit is not used [\[1\]](#ref-1).

To the gun, a vibrating tine and a moving car are the same thing: a beat at some frequency. The speed on a fork is its frequency divided by the gun's Hz per mph. Take forks marked 35 mph and 65 mph. The marks are made up.

| Band | Hz per mph | 35 mph fork | 65 mph fork |
|---|---:|---:|---:|
| X | 31.4 | 1,099 Hz | 2,040 Hz |
| K | 72.0 | 2,521 Hz | 4,682 Hz |

_My calculation from the table in section 03. The plan does not give fork frequencies._

So a fork belongs to one band. The X band 35 mph fork vibrates at 1,099 Hz. In front of a K band gun it reads $$1{,}099 / 72.0 = 15.3$$ mph. The plan tells operators not to mix forks between units [\[1\]](#ref-1). A musician's A fork, 440 Hz, would read 9.8 km/h on a K band gun.

Moving radar is checked with two forks at once. A low-speed fork stands in for the road and a high-speed fork for the target, and the display should show the difference [\[1\]](#ref-1). With the two forks above that is 65 − 35 = 30 mph.

## 11. Try it

Plain Python, no packages. It recomputes the numbers of sections 03, 04, 06, 07, 09 and 10.

```python
from math import cos, radians

C = 299_792_458                      # m/s, speed of light
f0 = 24.150e9                        # Hz, K band

def shift(kmh, angle=0):             # two-way Doppler shift in Hz
    return 2 * (kmh / 3.6) * cos(radians(angle)) * f0 / C

def reading(hz):                     # what the gun displays, in km/h
    return hz * C / (2 * f0) * 3.6

print(round(shift(100)))                              # 4475
print(round(C / f0 / 2 * 1000, 3))                    # 6.207 mm of road per beat
for angle in (10, 20, 30):
    print(angle, round(reading(shift(100, angle)), 1))    # 98.5, 94.0, 86.6

gate = 0.05                                           # seconds the counter listens, made up
cycles = int(shift(100) * gate)                       # a counter sees whole cycles only
print(cycles, round(reading(cycles / gate), 2))       # 223 99.66
print(round(reading(shift(190) - shift(90)), 1))      # 100.0, moving radar: closing minus patrol
print(round(shift(35 * 1.609344)))                    # 2521, a 35 mph K band tuning fork
```

Output:

```text
4475
6.207
10 98.5
20 94.0
30 86.6
223 99.66
100.0
2521
```

## Sources

<span id="ref-1"></span>\[1\] Poole, R. (2018). _Radar / Lidar Operator, 8 hours_ [Basic Police Training Course elective, revised 4 January 2018]. ALETA. [https://media.ark.org/dps/Radar-Lidar-Operator-Lesson-Plan.pdf](https://media.ark.org/dps/Radar-Lidar-Operator-Lesson-Plan.pdf)

<span id="ref-2"></span>\[2\] Wikipedia. _Radar speed gun_. Accessed 28 November 2026. [https://en.wikipedia.org/wiki/Radar_speed_gun](https://en.wikipedia.org/wiki/Radar_speed_gun)

<span id="ref-3"></span>\[3\] Wikipedia. _Doppler radar_, section "Frequency variation". Accessed 28 November 2026. [https://en.wikipedia.org/wiki/Doppler_radar](https://en.wikipedia.org/wiki/Doppler_radar)

<span id="ref-4"></span>\[4\] NIST. _CODATA value: speed of light in vacuum_. [https://physics.nist.gov/cgi-bin/cuu/Value?c](https://physics.nist.gov/cgi-bin/cuu/Value?c)

_Cover photo: "Light trails near Paris, 27 May 2022" by Pierre Blaché, CC0, from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Light_trails_near_Paris%2C_27_May_2022.jpg). Cropped._
