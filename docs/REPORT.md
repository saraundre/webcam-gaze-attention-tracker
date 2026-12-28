# Webcam gaze and attention tracking: report

## Summary

A webcam and a short calibration are enough to tell roughly where a person looks on a laptop screen.
On ten people who were not used for any choice, the estimate is off by 5.1 cm on average (95%
interval 4.5 to 5.7), or 5.6 degrees. Always answering the same point gives 9.4 cm. The correct half
of the screen is named in 86% of pictures for left and right, and in 74% for top and bottom.

That supports questions such as "how long did the person look at the left panel?" It does not support
questions about single words, buttons or lines of text.

## 1. The question

Looking at something is not the same as paying attention to it, but the two are close enough that
time spent looking, called dwell time, is widely used as a stand-in for visual attention. Measuring
it normally takes an eye tracker with infrared light. This project asks how far an ordinary webcam
gets, using a free face model and a simple calibration, and which statements about dwell time the
result can carry.

## 2. Method

### 2.1 From a picture to five numbers

The MediaPipe Face Landmarker returns 478 points on the face, including the centre of each iris
[1, 2], and a matrix that says how the head is turned. From these the program keeps:

| Number | Meaning |
|---|---|
| Iris across | distance of the iris centre from the middle of the eye, along the line between the eye's two corners |
| Iris down | the same, at right angles to that line |
| Lid opening | distance between the upper and the lower lid |
| Yaw | head turned left or right, in degrees |
| Pitch | head turned up or down, in degrees |

The first three are divided by the width of the eye and averaged over both eyes. A person who leans
back has smaller eyes in the picture, but the iris still sits at the same share of the eye's width.
Lid opening is useful because the upper lid follows the eye when it looks down.

A frame counts as "eyes closed" when the lid opening is under 0.15 eye widths. Such frames give no
gaze point.

### 2.2 Calibration

People differ in the shape of their eyes and in how much they turn the head instead of the eyes. The
program therefore learns from each person, by showing 16 dots one after another. At each dot it
waits 0.8 seconds for the eyes to arrive and then takes the median of the five numbers over one
second.

A ridge regression links these to the known positions of the dots. It is an ordinary linear
regression with a penalty on large weights. With 16 dots and five numbers, plain regression can fit
accidents of the calibration; the penalty limits that.

Before fitting, each number is divided by a fixed size, roughly how much it varies while someone
looks around a screen (0.05 eye widths for the iris across, 5 degrees for yaw, and so on). Dividing
by the spread seen in the calibration itself would be risky. If the head happened to stay still
during calibration, its small tremor would be blown up into a strong signal.

### 2.3 From gaze points to dwell time

The gaze point is smoothed with a running median over five frames. The screen is divided into equal
zones. A point up to 15% of the screen outside the edge counts for the nearest zone, because the
estimate is not precise enough to say that such a point was off the screen. Points further out count
as off screen.

Each frame stands for the time until the next one, at most a quarter of a second, so a camera that
stops for a moment does not add attention. The program reports seconds, share, number of visits and
longest visit for each zone (a blink ends a visit), and separately the time off screen, with closed eyes and without a
visible face.

## 3. Evaluation

### 3.1 Data

MPIIFaceGaze [3] contains 37,667 webcam pictures of 15 people. They were taken while the people used
their own laptops on 7 to 67 different days each, in changing light and with free head movement. For each picture
the point on the screen the person was looking at is known.

Reading the data was checked first. Carrying each screen point into camera space, with the measured
screen size and position, has to land on the 3D point given in the dataset. It does for all 37,667
pictures, with a difference of 0.000 mm.

The pictures from days with any target outside the recorded screen were left out, because the screen
size cannot be right for those days: 1 day of one tuning person, and 19 days (1,345 pictures) of two
test people.

### 3.2 Procedure

The [evaluation plan](EVALUATION_PLAN.md) was written before any error was calculated.

- **Five people** (p00 to p04) were used to make all choices.
- **Ten people** (p05 to p14) were used for the results, with the choices fixed.

For each person and day with at least 50 usable pictures, the calibration takes 16 pictures and the
test uses all pictures after the 25th. The test is always later than the calibration, on the same
day. This is how the program is used, and it includes the shifts in posture that happen in between.
The ten people give 149 days and 14,808 test pictures.

Each person counts once: their errors are averaged first, and the result is the average over the ten
people with a 95% interval.

### 3.3 Choices on the first five people

Average error in centimetres, by set of numbers and number of calibration points, at the chosen
ridge strength of 1:

| | 9 points | 16 points | 25 points |
|---|---|---|---|
| Always the same point | 9.5 | 9.2 | 9.2 |
| Iris only | 5.1 | 4.7 | 4.5 |
| **Iris, yaw and pitch** | **4.4** | **3.9** | **3.7** |
| The same, with roll and head position | 4.6 | 4.1 | 3.8 |

Adding head roll and position did not help, so they were left out. A ridge strength of 1 was the best
or close to the best in every column. All values are in `results/tuning.json`.

## 4. Results

### 4.1 Main result

| Method | Error (cm) | 95% interval | Angle |
|---|---|---|---|
| Always the same point | 9.4 | 9.0 to 9.9 | 10.8° |
| Head only | 9.6 | 8.4 to 10.8 | 10.8° |
| Iris only | 5.6 | 4.8 to 6.3 | 6.2° |
| **Iris and head** | **5.1** | **4.5 to 5.7** | **5.6°** |

The program does better than the fixed point for every one of the ten people, by 4.3 cm on average
(3.6 to 5.1). The best person has an error of 3.7 cm, the worst 6.2 cm.

Nearly all the information is in the irises. On its own, the head is no better than a fixed point,
because people mostly move their eyes to look around a laptop screen. Adding the head to the iris
lowers the error by 0.5 cm on average, but the interval includes zero (-0.1 to 1.1) and more than
half of the gain comes from one person.

These ten people have a higher error than the first five (5.1 against 3.9 cm). The higher number is
the one to expect with new people.

### 4.2 Across and down

The error is 3.1 cm across and 3.4 cm down. The screens are about 29 cm wide and 18 cm high, so the
error is 11% of the width but 19% of the height. This decides which zones can be told apart:

| Zones | Correct zone | 95% interval | Fixed point |
|---|---|---|---|
| Left and right half | 86% | 83 to 89 | 50% |
| Top and bottom half | 74% | 70 to 78 | 49% |
| 2 x 2 | 66% | 61 to 70 | 25% |
| 3 x 3 | 43% | 38 to 48 | 11% |

About 2% of the pictures were wrongly called off screen.

### 4.3 Dwell time

Dwell time is a total, so mistakes in both directions partly cancel out. To see how much is left,
every picture was counted as the same length of time, and the time per zone was compared with the
truth for each day. The share of time credited to the wrong zone was:

| Zones | Wrong share | 95% interval |
|---|---|---|
| Left and right half | 9% | 7 to 11 |
| Top and bottom half | 15% | 12 to 18 |
| 2 x 2 | 19% | 15 to 22 |

A difference between two zones that is smaller than this should not be read as a difference in
attention. The top and bottom halves and the dwell time were added after the first run on the ten
people; they were not in the plan. In this dataset people looked at all parts of the screen about
equally often, so these values describe that situation.

### 4.4 Calibration

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/error_by_calibration_dark.png">
  <img alt="Average error for ten people with 9 calibration points, 5.7 cm; 16 points, 5.1 cm; 25 points, 5.0 cm; and 16 points from an earlier day, 5.9 cm." src="../figures/error_by_calibration_light.png">
</picture>

- **Number of points.** Going from 9 to 16 points lowers the error by 0.6 cm (0.3 to 0.8). Going on
  to 25 changes little (0.1 cm, -0.1 to 0.3). The program uses 16.
- **An old calibration.** With the calibration of the person's previous day in the test, the error on
  the same pictures is 0.8 cm higher (0.2 to 1.5) than with a calibration from the same day. It is
  still far better than the fixed point, but a new calibration takes half a minute and is worth it.

### 4.5 Why the order of the pictures matters

If the calibration pictures are drawn at random from the whole day, the error falls to 4.6 cm. That
is 0.5 cm lower (0.3 to 0.7) than in the main test, with the same method and the same people. The
calibration then contains moments right next to the ones it is tested on. Nobody can calibrate on the
future, so 5.1 cm is the number that describes real use.

## 5. Relation to published work

Zhang and colleagues trained a deep network on whole face pictures and report 4.8 degrees on
MPIIGaze, the collection that MPIIFaceGaze was drawn from, without any calibration on the tested
person [3]. This project reaches 5.6 degrees with five numbers and 16 calibration points. The two
tests are set up differently, so the comparison is a rough one. The network needs thousands of
labelled pictures of other people to train; the program here needs no training data, and each step of it can be
inspected.

## 6. Limits

- The dataset holds single pictures. The accuracy of the gaze point is measured on real people, while
  smoothing, visits and timing over a video are tested on simulated gaze only.
- All pictures come from laptops with a screen of about 29 to 33 cm at a distance of about 50 cm. On a
  large monitor the angle is the better guide: 5.6 degrees are about 7 cm at 70 cm.
- Ten people are enough for an interval on the average, not for statements about groups, such as
  people with and without glasses.
- Dwell time says where the eyes rested. It does not say what the person was thinking about.

## 7. Repeating the results

Download [MPIIFaceGaze](http://datasets.d2.mpi-inf.mpg.de/MPIIGaze/MPIIFaceGaze.zip) (942 MB) and run:

```bash
python -m evaluation.dataset MPIIFaceGaze.zip landmarks/      # about 5 minutes
python -m evaluation.tuning landmarks/ results/tuning.json
python -m evaluation.evaluate landmarks/ results/results.json
python -m evaluation.figures results/results.json figures/
```

## References

1. Grishchenko I, Ablavatski A, Kartynnik Y, Raveendran K, Grundmann M (2020). Attention Mesh:
   High-fidelity Face Mesh Prediction in Real-time. [arXiv:2006.10962](https://arxiv.org/abs/2006.10962).
2. Ablavatski A, Vakunov A, Grishchenko I, Raveendran K, Zhdanovich M (2020). Real-time Pupil Tracking
   from Monocular Video for Digital Puppetry. [arXiv:2006.11341](https://arxiv.org/abs/2006.11341).
3. Zhang X, Sugano Y, Fritz M, Bulling A (2017). It's Written All Over Your Face: Full-Face
   Appearance-Based Gaze Estimation. IEEE Conference on Computer Vision and Pattern Recognition
   Workshops, 2299 to 2308. [doi:10.1109/CVPRW.2017.284](https://doi.org/10.1109/CVPRW.2017.284).
