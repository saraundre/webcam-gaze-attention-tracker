# Plan: how far can webcam dwell time be trusted?

Written on 28 December 2026, before any webcam gaze error was calculated on this dataset.

## Why

Webcam eye tracking is often used to say that a person looked at one part of a page for a certain share
of the time. The accuracy of a webcam tracker is reported in centimetres or degrees. That does not tell
the reader how far off such a share is.

## Questions

1. How far are webcam dwell-time shares from those of an infrared eye tracker, while people read, search
   and write?
2. Do they say more than one would know without a webcam, namely how other people divided their time on
   the same task?
3. Can the calibration, which is all that is known about a person at the start, tell how large the
   error will be for that person? Or is one error bar for everybody just as good?

## Data

The Eye of the Typer dataset (Papoutsaki, Gokaslan, Tompkin, He and Huang, 2018): 51 people, 27 on a
laptop and 24 on a desktop PC with a 24-inch screen. Webcam video at 640 x 480 and a Tobii Pro X3-120
eye tracker ran at the same time. Each person clicked on nine dots at the start, worked through four
questions (read a results page and the pages behind it, then write an answer), and about 20 minutes
later watched the nine dots again.

**Split.** Fifteen people are used for all choices: P_01 and P_02, whose files were opened to learn the
format, and thirteen drawn at random within computer type (seed 20261228): P_13, P_19, P_23, P_27, P_31,
P_38, P_40, P_45, P_50, P_54, P_57, P_58, P_62. The other 36 people are analysed once, after the choices
are committed.

## Method under test

The method of this repository, unchanged: iris position, lid opening, head yaw and pitch, and a ridge
regression. The typical spreads and the ridge strength stay as they were set on MPIIFaceGaze. The
calibration uses only the nine dots at the start, with frames from shortly before the clicks, one median
per dot. The aim is the position of the dot, not the eye tracker, because a real user has no eye tracker.

## Unit and outcomes

- A **piece** is one person, one question and one phase (reading or writing), with all its recordings
  taken together. It needs at least 20 seconds in which both trackers have a gaze point.
- **Time that counts.** The main analysis uses the moments in which the eye tracker finds the gaze on the
  screen. What the webcam reports while the eye tracker has no gaze on the screen, for example during
  looks at the keyboard, is reported separately.
- **Main outcome:** the difference between the webcam's and the eye tracker's share of time in the left
  half of the screen, in percentage points, without sign.
- **Second outcome:** the same for the top half.
- Also reported: quarters, error in centimetres and degrees at the start and at the end, and the
  correlation between the two trackers over people within each task.
- The **person** is the unit for every average and interval. A person's pieces are averaged first.

## Comparisons

**Question 2.** The webcam against two guesses: an equal split, and the average share of the other people
in the same task.

**Question 3.** Three kinds of 95% error bar for a share:

- *From the calibration alone.* Leave out one dot at a time to see how far the calibration misses, draw
  many plausible calibrations from that, and take the spread of the resulting shares. Only errors shared
  by the whole session are drawn. Noise from frame to frame is already in the estimates.
- *One size for all.* The size that covered 95% of the pieces of the fifteen people.
- *Personal, scaled.* The bar from the calibration, stretched by one factor learned from the fifteen
  people.

The question is whether the personal, scaled bar beats the one-size bar on the 36 people: a lower
interval score (which rewards narrow bars and punishes misses) at similar coverage, and a clear relation
between the predicted and the actual error. Good coverage alone does not count as a success, because the
factor is chosen to give it. If the personal bar is not better, the conclusion is that the calibration
does not tell how far off a session will be.

## Checks before the main analysis, on the fifteen people

- Time lag between webcam and eye tracker, measured and set by one rule for everybody.
- Error of the eye tracker itself against the known dots at the end, and a limit above which a person's
  eye-tracker data are not used as the truth.
- If either check fails, the study stops there.

## Limits known in advance

The eye tracker has an error of its own. Screens are those of 2017 offices, in one laboratory. The nine
clicked dots are not the sixteen watched dots of the program, so factors learned here may not carry over.
