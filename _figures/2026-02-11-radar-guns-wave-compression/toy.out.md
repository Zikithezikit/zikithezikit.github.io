## Case: K band, 100 km/h, head on
v = 27.778 m/s
wavelength = 1.241 cm
delta f (2 v f0 / c) = 4475.3 Hz
delta f exact        = 4475.3 Hz
relative difference  = 9.34e-08
v / c                = 9.27e-08
f0 * (1 + v/c) = f0 + 2237.7 Hz (one way)
back to speed        = 100.000 km/h
shift / f0           = 1.85e-07

## Bands at 100 km/h
| band | f0 (GHz) | shift at 100 km/h (Hz) | Hz per km/h | Hz per mph |
|---|---:|---:|---:|---:|
| X | 10.525 | 1,950 | 19.5 | 31.4 |
| K | 24.15 | 4,475 | 44.8 | 72.0 |
| Ka (low end) | 33.4 | 6,189 | 61.9 | 99.6 |
| Ka (high end) | 36.0 | 6,671 | 66.7 | 107.4 |

## Cosine effect, K band, true speed 100 km/h
| angle | cos | shift (Hz) | reading (km/h) | low by (km/h) |
|---:|---:|---:|---:|---:|
| 0 | 1.0000 | 4,475 | 100.0 | 0.0 |
| 5 | 0.9962 | 4,458 | 99.6 | 0.4 |
| 10 | 0.9848 | 4,407 | 98.5 | 1.5 |
| 20 | 0.9397 | 4,205 | 94.0 | 6.0 |
| 30 | 0.8660 | 3,876 | 86.6 | 13.4 |
| 45 | 0.7071 | 3,165 | 70.7 | 29.3 |
| 60 | 0.5000 | 2,238 | 50.0 | 50.0 |

## Gun 5 m beside the lane, car 30 m down the road (made up)
angle = 9.5 deg, cos = 0.9864
shift = 4,414 Hz, reading = 98.6 km/h

## Counting wavelengths
wavelength = 12.414 mm, half = 6.207 mm
beats per second = v / (lambda/2) = 4,475
car travel per beat = 6.21 mm; beats per metre = 161.1

## The counter: cycles in a gate
gate 50 ms: 223.77 cycles -> counts 223 or 224 -> 4,460 or 4,480 Hz -> 99.66 or 100.10 km/h; one count = 20 Hz = 0.45 km/h
gate 250 ms: 1118.83 cycles -> counts 1118 or 1119 -> 4,472 or 4,476 Hz -> 99.93 or 100.02 km/h; one count = 4 Hz = 0.09 km/h
gate for one count = 1 km/h: 22.3 ms; = 1 mph: 13.9 ms
car travel in 50 ms at 100 km/h: 1.39 m
| window | cycles at 100 km/h | one count (Hz) | one count (km/h) | car travel (m) |
|---:|---:|---:|---:|---:|
| 10 ms | 44.8 | 100.0 | 2.23 | 0.28 |
| 22.3 ms | 99.8 | 44.8 | 1.00 | 0.62 |
| 50 ms | 223.8 | 20.0 | 0.45 | 1.39 |
| 250 ms | 1,118.8 | 4.0 | 0.09 | 6.94 |
X band, one count = 1 km/h: 51.3 ms
sum frequency in the mixer: 48,300,004,475 Hz

## The tone the operator hears (K band)
50 km/h -> 2,238 Hz
100 km/h -> 4,475 Hz
150 km/h -> 6,713 Hz

## Beam width = 2 d tan(angle / 2), feet
| 18° | 250 ft | 79 ft | 80 ft | 24 m |
| 18° | 500 ft | 158 ft | 160 ft | 48 m |
| 18° | 1,000 ft | 317 ft | 320 ft | 97 m |
| 11.5° | 250 ft | 50 ft | 50 ft | 15 m |
| 11.5° | 500 ft | 101 ft | 100 ft | 31 m |
| 11.5° | 1,000 ft | 201 ft | 200 ft | 61 m |
18° at 250 ft: 24.1 m wide, 6.5 lanes of 3.7 m

## Moving radar: patrol 90 km/h, oncoming target 100 km/h (made up)
high Doppler = 8,503 Hz, low Doppler = 4,028 Hz, difference = 4,475 Hz -> 100.0 km/h
ground return 10° off axis: low = 3,967 Hz -> patrol 88.6 km/h, target 101.4 km/h

## Tuning forks (speeds made up)
X band: 35 mph fork = 1,099 Hz, 65 mph fork = 2,040 Hz
K band: 35 mph fork = 2,521 Hz, 65 mph fork = 4,682 Hz
X band 35 mph fork in front of a K band gun reads 15.3 mph
A 440 Hz fork reads 9.8 km/h on K band
