# Webcam gaze and attention tracking

Estimates where a person is looking on the screen, and for how long, from an ordinary webcam. It
finds the face and the irises with MediaPipe, learns the link between eye position and screen
position from 16 calibration dots, and adds up the time spent on each part of the screen.

Tested on webcam pictures of ten people at their own laptops, from a public dataset, the estimate is
off by **5.1 cm** on average on a screen about 29 cm wide. It names the correct half of the screen, left or right, in **86%** of
pictures.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/error_by_method_dark.png">
  <img alt="Average error on the screen for ten people. Always the same point: 9.4 cm. Head only: 9.6 cm. Eyes only: 5.6 cm. Eyes and head, which the program uses: 5.1 cm." src="figures/error_by_method_light.png">
</picture>

Small dots are people. The large dot is their average and the line its 95% interval.

**How far the times can be trusted.** On a second dataset, 33 people read and wrote while a webcam and an
infrared eye tracker recorded them together. With this program, the share of time in the left half of the
screen was off by 8 percentage points on average, and in the top half by 21. More than half of the left and
right error is a shift that stays for the session, so a longer recording removes only part of it. On the
same videos UniGaze, a public neural network, combined with the position of the head, was off by 3 and 14
points. With this program, the left share was nearly always within 26 points for 29 of the 33 people. For
the other four it was off by 25 to 39 on average. Compare areas side by side, and give one error for the
whole session. The study is in [paper/paper.pdf](paper/paper.pdf).

## How it works

```mermaid
flowchart LR
    A["Webcam<br/>picture"] --> B["Face model<br/>478 points and<br/>head rotation"]
    B --> C["Five numbers<br/>iris across, iris down,<br/>lid opening, yaw, pitch"]
    C --> D["Your calibration"]
    D --> E["Point on<br/>the screen"]
    E --> F["Time per zone,<br/>picture, CSV"]
```

1. MediaPipe finds 478 points on the face, five of them on each iris, and how the head is turned.
2. Five numbers are kept: where the iris sits between the corners of the eye, how far down it sits,
   how open the lids are, and the head's yaw (left and right) and pitch (up and down). The first three
   are measured in eye widths, so the size of the face in the picture and a sideways tilt of the head
   do not change them.
3. During calibration the person looks at 16 dots. A ridge regression learns how these five numbers
   map to a point on the screen for this person, camera and seat.
4. While tracking, each frame becomes a point on the screen. The point belongs to a zone of the
   screen, or the frame is counted as off screen, eyes closed or no face.
5. The seconds in each zone are added up. This is the dwell time, a common stand-in for visual
   attention.

The camera pictures stay on the computer and are not saved. Only the calibration and the estimated
points are. MediaPipe itself sends Google usage and performance metrics, without the pictures, as its
[privacy notice](https://goo.gle/mediapipe-privacy) explains.

## Getting started

Python 3.11 or later and a webcam.

```bash
pip install -r requirements.txt
python -m gaze calibrate
python -m gaze track --seconds 60
```

`calibrate` shows the dots one by one on the full screen and takes about half a minute. Sit as you
normally would, with light on your face. `track` writes a folder in `sessions/` with:

| File | Content |
|---|---|
| `gaze.csv` | one line per frame: time, zone or state, and the point as a fraction of the screen |
| `summary.json` | seconds, share, visits and longest visit for each zone; time off screen, with eyes closed, or without a face |
| `attention.png` | the picture below |

<img alt="Example of attention.png from a simulated minute of gaze: a screen in four zones with the seconds and share of each, shaded where the gaze rested." src="figures/example_session.png" width="560">

Zones are named by row and column: `r1c2` is the top row, second column. A visit is an unbroken stay
in one zone; a blink ends it.

The first run downloads the face model (3.8 MB) from Google and checks its fingerprint.

### Options

| Option | Default | Meaning |
|---|---|---|
| `--source` | `0` | camera number, or a video file |
| `--calibration` | `calibration.json` | where the calibration is kept |
| `calibrate --dots` | `4x4` | rows x columns of dots |
| `track --zones` | `2x2` | rows x columns of screen zones |
| `track --seconds` | none | stop after this long; otherwise Ctrl+C stops |
| `track --out` | `sessions/<date and time>` | folder for the results |

## How accurate it is

Measured on [MPIIFaceGaze](https://www.mpi-inf.mpg.de/departments/computer-vision-and-machine-learning/research/gaze-based-human-computer-interaction/its-written-all-over-your-face-full-face-appearance-based-gaze-estimation),
a public collection of webcam pictures of people using their own laptops in everyday life. Each
calibration uses 16 pictures of a person and is tested on pictures of the same person taken later that
day.
All choices were made on five people; the numbers below come from the other ten.

| | Result | 95% interval | Guessing |
|---|---|---|---|
| Distance on the screen | **5.1 cm** | 4.5 to 5.7 | 9.4 cm |
| Angle | **5.6°** | 5.0 to 6.2 | 10.8° |
| Correct half, left or right | **86%** | 83 to 89 | 50% |
| Correct half, top or bottom | **74%** | 70 to 78 | 49% |
| Correct quarter (2 x 2) | **66%** | 61 to 70 | 25% |
| Correct zone of nine (3 x 3) | **43%** | 38 to 48 | 11% |

"Guessing" always answers the average calibration point.

**What this means in use**

- Zones side by side can be told apart better than zones above each other. The iris moves further
  across than down, and the lids cover part of it when the person looks down.
- Two to four large zones are realistic. Which word or button a person looks at is not.
- Total time is more reliable than single frames, because opposite mistakes cancel, but it is not
  exact. When people looked at all parts of the screen about equally, the reported share of a half was
  off by 7 percentage points for left and right and by 14 for top and bottom; the share of a quarter
  was off by 9. If someone looks at one zone only, little cancels, and the percentages in the table
  apply.
- Calibrate each time. A calibration from an earlier day adds 0.8 cm of error.

The [report](docs/REPORT.md) explains the method, the choices and the full results.

## Project structure

```
gaze/
  face.py           face model: download, check, run
  features.py       face points to five numbers
  calibration.py    ridge regression from the numbers to the screen
  dwell.py          zones, smoothing, time per zone
  tracker.py        calibration and tracking loops, saved results
  picture.py        attention.png
  screen.py         calibration dots, true screen size
evaluation/
  dataset.py        reads MPIIFaceGaze and runs the face model once
  tuning.py         choices made on five people
  evaluate.py       results on the other ten
  figures.py        figures
video_study/
  dataset.py        reads Eye of the Typer and runs the face model once
  analyse.py        shares of time, plausible calibrations, error bars
  study.py          choices on the first group, one run on the others
  extra.py          analyses made after the results were known
  click_check.py    where people look just before a click
  eye_pixels.py     a second tracker: small grey pictures of the eyes, after WebGazer
  network.py        a third tracker: the neural network UniGaze (needs PyTorch and its weights)
  trackers.py       the three trackers on the same videos
  trackers_extra.py analyses made after that comparison
  figures.py        figures of the results
  method_figures.py drawings of the method, with simulated gaze
tests/              70 tests on simulated faces and simulated gaze
results/            all numbers quoted here, as JSON
docs/               report and evaluation plan
paper/              the looking-time study: paper and plan
```

## Tests

```bash
python -m unittest discover -s tests -t .
```

The tests need no camera. A simulated person looks at known points, and the program has to return
the time spent in each zone.

## Licence

The code is under the MIT licence. MPIIFaceGaze is not part of this repository; it is licensed for
non-commercial use (CC BY-NC-SA 4.0), and only averages and error figures computed from it appear
here. The face model is downloaded from Google and has its own terms. The weights of UniGaze are not part of
this repository; their licence allows non-commercial use only.
