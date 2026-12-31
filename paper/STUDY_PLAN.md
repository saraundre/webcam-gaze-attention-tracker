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

## Additions, 28 December 2026

Written after the dwell shares of P_01 and P_02 had been seen and before those of anybody else.

**Two more error bars.** Hawkins (2023) turns a calibration log into an error bar for dwell time by
drawing a new error for every gaze point. The method was tried on simulated data. If the errors of a
real session are shared by all its gaze points, such a bar is far too narrow. Two bars are added to test
this and to see where the information in a personal bar comes from:

- *A new error at every point.* For every gaze point, one of the misses of the person's calibration is
  drawn. This follows the idea of Hawkins (2023), not the published program.
- *Same calibration error for everybody.* The bar from the calibration, but with the average miss of the
  fifteen people in place of the person's own. It still knows where on the screen the person's gaze was,
  so it separates "this gaze lay close to the border" from "this calibration was poor".

**Question 4. Does recording for longer help?** Each person's joint time is cut into stretches of 10, 20,
40, 80, 160 and 320 seconds, and the error of the left share is averaged over stretches and then over
people. For comparison, each person's own scatter around the eye tracker is centred on zero and handed out
again to random moments, which is what a new error at every point would look like. If that were the
nature of the error, a longer stretch would help. If the session shares one error, it levels off.

**Question 5. Groups.** The webcam's average share over people minus the eye tracker's, with its sign,
and the correlation over people within each task. This tells whether a group average is safer than the
number of one person.

**Question 6. Do the dots at the end repair the shares?** Kosel et al. (2026, preprint) compared webcam and
infrared recordings made in separate sessions, found that offsets of the person limit the webcam, and
named a correction with known targets as untested. Here both trackers ran at once and the nine dots came
back about 20 minutes later. The webcam's error on those dots, whose places are known without any eye
tracker, is used in one of three ways: subtract its average from all estimates, subtract it gradually
with the time since the start, or fit the calibration on both sets of dots. One of the three is chosen on
the fifteen people. Outcome: the error of the shares with the dots at the end minus the error without
them, on the 36 people. This addition was written after the fifteen people's first three had been seen.

**Eye tracker's own error.** It is checked at the clicks of the start test, which everybody has, and on
the dots at the end where their positions were saved. A person is left out when the median distance is
more than 3 cm in either check.

## Locked choices, 28 December 2026

Written after the results of the fifteen people and before any webcam estimate or dwell share of the
other 36 was calculated. The numbers are in `results/dwell_choices.json`.

**Checks.** Both passed. The webcam's time stamps run ahead of the eye tracker's by about 0.43 s on
laptops (0.40 to 0.48) and 0.08 s on PCs (0.10 ahead to 0.04 behind), the same on the dots and in the
tasks. The eye tracker's error is under 3 cm for all but one person.

**Main contrast for each question, all on the left half.** Everything else is secondary.

1. Error of the webcam's share, averaged over people.
2. That error minus the error of the average of the other people in the same task. This average comes
   from the infrared tracker, so it is a strong guess that a webcam user would not have.
3. Interval score of the personal, scaled bar minus that of the bar with the same calibration error for
   everybody. "The calibration tells how large the error will be" needs a lower score here and a positive
   relation over people between predicted and actual error. If the personal bar beats only the one-size
   bar, the conclusion is weaker: where the gaze lay says something, the person's calibration does not.
4. Error by length of the stretch, measured and with the scatter handed out again.
5. Average of the webcam's share minus the eye tracker's, with its sign.
6. Change of the error when the calibration is fitted on both sets of dots. Subtracting the average
   error at the end is secondary. It shows whether the gain comes from the shift alone, since the second
   set also doubles the number of dots.

**Changes to the plan above, made after seeing the results of the fifteen people.**

- The time lag is set by one rule for each type of computer, not one for everybody.
- Thirteen of the fifteen people are used. P_27's eye tracker is off by about 4 cm, and P_54 has no
  eye-tracker data after the first dots.
- The size of every bar is the one with the lowest interval score, not the one that covers 95% of the
  pieces. Many true shares are exactly 100%, and a bar that ends at 99.9% then counted as a miss, which
  pushed the size to the largest value allowed.
- Every bar is widened by one percentage point on each side before it is scored.
- Results are also given for reading and writing apart.

**Before the single run.** `python -m video_study.study structure` prints what is there for each of the 36
people (dots, pieces, eye tracker's error) and no webcam estimate. The people left out are fixed by it.

**People left out, fixed before the run by the structure check.** Three of the 36: P_33 (the eye tracker
was off during the tasks), P_55 (every task shorter than 20 seconds) and P_61 (eye tracker off by 7.9 cm on
the dots at the end). That leaves 33 people. Four of them have no usable dots at the end (P_37, P_39, P_51,
P_63), so question 6 rests on 29 people. Two of the 29 have fewer than nine (P_14 eight, P_35 seven).

## After the run, 28 December 2026

- The test step was run a second time to add the missing degrees for two people without a recorded viewing
  distance. All other results were identical.
- A check of the code after the run found an error in the dots at the end. In the file of P_14 the log of
  the dots has a gap of 3 seconds, so the window of one dot also held frames of the next. Windows now end
  3 seconds after a dot appeared. The same rule was applied to the first group, and the locked choices did
  not change. Question 6 changed from 0.1 (-2.0 to 2.7) to -0.8 (-2.3 to 0.7) percentage points. No other
  result changed. Both versions are in the project's version history.
- All analyses in `video_study/extra.py` were made after the results were known.
- Of the three ways to use the dots at the end (question 6), subtracting the shift gradually over time was
  never calculated, neither on the first group nor later.
- For question 3 the plan first named the one-size bar as the comparison. The locked choices replaced it
  by the bar with the same calibration error for everybody, which is the stricter test.
- A second check of the text, after the paper had been drafted, showed how much of the left-half results
  rests on four people with errors of 25 to 39 points. The results without them, the shift taken from other
  parts of the session, and the eye tracker's own sideways offset were then added to `extra.py`. The paper
  now gives the error bar with a new error at every point as planned (154 of 214 missed) and names the
  version centred on the webcam's share as an addition (129 missed).

## Question 7, added 28 December 2026 after the main results

**Status of this question.** It was added after the results of questions 1 to 6 were known for the same 33
people. They are not a fresh test group for it. What has not been looked at is anything about the clicks
of these 33 people outside the dots.

**Question.** Taking away a person's lasting shift would cut the error of the left share from 8.4 to 3.7
points, but that needs the eye tracker. People click during the tasks, a web page knows where, and people
tend to look at what they click. Can the clicks repair the shares?

**Clicks that count.** Clicks in the eight reading and writing tasks, by the exact name of the task. Clicks
less than one second and 1 cm apart are one click. A click needs at least three webcam frames with a face
in its window.

**Check before any webcam error is looked at, on the thirteen usable people of the first group.** With the
eye tracker: where is the gaze just before a click? The window is the one of four with the smallest
average distance: 0.8 to 0.2, 0.6 to 0, 0.4 to 0 and 0.2 to 0 seconds before the click. The question is
dropped if one of these fails:

- at least 10 of the 13 people have 5 or more clicks that count;
- the median distance between gaze and click, taken per person and then over people, is at most 3 cm;
- the average sideways offset between gaze and click over people is at most 1 cm.

**Result of the check: not passed, question 7 dropped.** With the window chosen by the rule (0.8 to 0.2
seconds before the click), all 13 people had 5 or more clicks (10 to 63) and the median distance between
gaze and click was 2.0 cm. The gaze was on average 1.04 cm to the left of the click, just over the limit
of 1 cm. Two of the other windows would have passed this limit, but the rule does not choose them. The
clicks of the 33 people were not opened and no webcam estimate was compared with a click, so this says
nothing about whether clicks would repair the shares. A later study would have to allow for people looking
to the left of what they click. Numbers: `results/click_check.json`, code: `video_study/click_check.py`.

## Question 8, added 1 January 2027: is the lasting error a fault of one program?

**Status.** Written after all results above were known, for the same 33 people. No gaze point of another
tracker had been calculated for anybody. Code: `video_study/eye_pixels.py`, `video_study/trackers.py`.

**Why.** Everything above rests on one webcam method. The shift that stays with a person could come from
this method, or from what every method has to work with: the person, the camera, the seat and nine clicks.
The recordings allow a test, because any other method can be run on the same videos.

**Trackers.** All of them get the same frames, the same nine clicked dots, the same rule for closed eyes
and the same analysis code.

1. *Landmarks.* The method of this repository, unchanged.
2. *Eye pixels.* The method used by WebGazer: each eye is cut out along the lids, shrunk to 10 by 6 pixels,
   turned grey, its brightness evened out, and the 120 numbers go into a ridge regression. This is our own
   version in Python. The brightness step gives the same numbers as WebGazer's own function in Chrome, and
   the small grey eyes differ by about 2 of 255 grey levels. It learns from the nine dots only. WebGazer
   itself goes on learning from every click, and its built-in setting (ridge 0.00001, no free level) is
   reported next to ours.
3. *A neural network.* UniGaze (Qin et al., 2026), a public network that reads the direction of gaze from a
   picture of the face. It was trained by its authors on five other collections of people. We use the ViT-B/16
   joint version, unchanged. Each face is first turned upright and brought to the same distance (Zhang et
   al., 2018), with the picture's width as a guess for the webcam's unknown focal length. The network gives a
   line of sight. Its output is used in one of two forms: the two angles, or the point where the line meets
   the plane of the webcam, which also takes into account where the head is. A small ridge regression on the
   nine dots leads from there to the screen. Code: `video_study/network.py`. On random input it gives the
   same output as the vision transformer of the timm library with the same weights.

**Choices, on the first group only.** Ridge strength, and for the network also the form of its output. The
setting with the smallest distance from the nine dots at the end is taken (nine ridge values from 0.01 to 100). The places of these dots are
known without an eye tracker, and they cover the whole screen, so the choice does not reward a tracker
that calls everything the centre. The first tracker's settings came from another dataset, so this rule
favours the new ones.

**Entry check, on the first group.** A tracker goes on to the questions below only if

- its distance from left-out dots at the start is smaller than that of a guess at the centre of the other
  dots, and
- its sideways gaze goes with the eye tracker's from moment to moment with an average correlation of at
  least 0.5.

If it fails, this is reported and its results on the 33 people are shown without conclusions.

**Questions on the 33 people.** Averages and intervals over people, as before.

- *8a. Error.* The error of the left share for each tracker, and its difference from the first tracker in
  the same people. The top half is second.
- *8b. Is there a lasting shift?* The part of the variation of the sideways shift that lies between people.
  Yes if the 95% interval lies above 0.5, no if it lies below, otherwise unclear. With it, the error after
  taking away the shift of the person's other pieces.
- *8c. Do two trackers have the shift in the same people?* Rank correlation over people of the average
  sideways shift. Yes if the interval lies above 0.3, no if it lies below, otherwise unclear. It is shown
  with and without the four people with very large errors, next to the largest value that the repeatability
  of the two shifts allows. "Yes" would mean that changing the program alone does not remove the shift. It
  would not tell which of the person, the camera, the seat or the clicks it comes from. Both shifts are
  measured against the same eye tracker, so an error of the eye tracker would make them look alike. Two
  checks: the correlation after correcting the eye tracker by its own offset at the clicked dots, and the
  correlation of the misses at the dots at the end, which need no eye tracker.
- *8d. Length.* The error at 10 and at 320 seconds in the people who have both.
- *8e. A warning without an eye tracker.* If two trackers err in different people, a difference between
  their left shares would tell whose share is far off. This is what the calibration could not do (question
  3). Rank correlation over people between that difference and the error of the first tracker's share. Yes
  if the interval lies above zero. The first two trackers are the main pair.
- Also reported: the average of the trackers' gaze points, as a tracker of its own.

**What would change the message of the paper.** A tracker whose left error is clearly smaller and whose
shift does not last. That would become the main news.
