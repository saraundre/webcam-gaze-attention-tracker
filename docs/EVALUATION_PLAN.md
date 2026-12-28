# Evaluation plan

Written on 28 December 2026, before any gaze error was calculated.

## Data

MPIIFaceGaze: 37,667 webcam pictures of 15 people using their own laptops over days or weeks. Each
picture comes with the point on the screen the person was asked to look at. The camera is the one
built into the laptop, and nothing held the head still.

**Left out.** Days on which any target lies outside the recorded screen. The recorded screen size
cannot be right for those days, so neither can distances in centimetres.

**Missing.** Pictures with no face found, or with closed eyes, give no gaze estimate. They are
counted and reported.

## Two groups of people

- **Tuning people, p00 to p04.** All choices are made here: ridge strength, the limit for closed
  eyes, whether the two eyes are averaged, the number of calibration points, the off-screen margin.
- **Test people, p05 to p14.** Run once, after the choices are fixed. The headline numbers come from
  these ten people only.

## Main test: calibrate, then use later the same day

For each person and day with at least 50 usable pictures, in recorded order:

- calibration uses the last N pictures up to the 25th (N = 9, 16 or 25);
- the test uses every picture after the 25th.

The test pictures are therefore the same for every N, and always later than the calibration.

## Compared

| Name | What it uses |
|---|---|
| Floor | always answers the average calibration point |
| Head only | head rotation and position |
| Iris only | iris position in the eye and lid opening |
| Iris and head | both; this is what the program uses |

## Measures

- Distance on the screen between the estimated and the true point, in centimetres. Estimates are not
  cut to the screen.
- Angle between the estimated and the true gaze direction, from the centre of the face.
- Share of pictures put in the right part of the screen: left or right half, 2 by 2, 3 by 3.
- Share of pictures wrongly called off screen.

Each person gets one number per measure, over all their test pictures. The result is the mean over
people, with a 95% interval over people.

## Two further questions

1. **Can yesterday's calibration be used today?** The same test pictures, with the calibration
   taken from the person's previous day in the test.
2. **What would a shuffled split have shown?** Calibration pictures drawn at random from the whole
   day. This is a comparison only, because it lets the calibration see the period it is tested on.

## What these pictures cannot test

They are single pictures, not video. Dwell time, smoothing and blinks over time are tested on
simulated data, where the right answer is known.
