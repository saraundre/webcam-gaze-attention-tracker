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
tracker had been calculated for anybody. The rules below were made stricter in the same night, still
before any gaze point of a new tracker. The first version is in the project's version history. Code:
`video_study/eye_pixels.py`, `video_study/network.py`, `video_study/trackers.py`.

**Why.** Everything above rests on one webcam method. The shift that stays with a person could come from
this method, or from what every method has to work with. The recordings allow a test, because any other
method can be run on the same videos.

**Trackers.** All of them get the same frames, the same nine clicked dots, the same rule for closed eyes
and the same analysis code. All of them take the place of the face and the eyes from the same program,
MediaPipe.

1. *Our tracker.* The method of this repository, unchanged.
2. *Eye pixels, after WebGazer.* Each eye is cut out along the lids, shrunk to 10 by 6 pixels, turned grey,
   its brightness evened out, and the 120 numbers go into a ridge regression. This is our own version in
   Python. The brightness step gives the same numbers as WebGazer's own function in Chrome, and the small
   grey eyes differ by about 2 of 255 grey levels. It is not a test of WebGazer: our version learns from the
   nine dots only, while WebGazer goes on learning from clicks and cursor movements. WebGazer's built-in
   setting for the regression (ridge 0.00001, no free level), without its smoothing over time, is reported
   next to ours.
3. *Neural network.* UniGaze (Qin et al., 2026), a public network that reads the direction of gaze from a
   picture of the face. It was trained by its authors on five other collections of people. We use the ViT-B/16
   joint version, unchanged. Each face is first turned upright and brought to the same distance (Zhang et
   al., 2018), with the picture's width as a guess for the webcam's unknown focal length. The network gives a
   line of sight. Its output is used in one of two forms: the two angles, or the point where the line meets
   the plane of the webcam, which also takes into account where the head is. A small ridge regression on the
   nine dots leads from there to the screen. On random input our code gives the same output as the vision
   transformer of the timm library with the same weights.

**Choices, on the first group only.** Ridge strength (nine values from 0.01 to 100; if the best is the first
or the last, the row goes on in steps of ten, at most to 0.000001 and 1000000), and for the network also the
form of its output. The setting with the smallest distance from the nine dots at the end is taken. The places
of these dots are known without an eye tracker, and they cover the whole screen, so the choice does not reward
a tracker that calls everything the centre. Our tracker keeps its setting from another dataset. What the same rule would have
chosen for it is shown, so that a disadvantage would be seen. The distance from the dots at the end is the
measure that favours the new trackers most. No conclusion rests on it.

**Entry check, on the first group.** A tracker goes on to the questions below only if

- its distance from left-out dots at the start is smaller than that of a guess at the centre of the other
  dots,
- its sideways gaze goes with the eye tracker's from moment to moment with an average correlation of at
  least 0.5, and
- it shows at least a quarter of a sideways movement (the average slope against the eye tracker), because a
  tracker that nearly always says "centre" can pass the other two.

Passing means that a tracker follows the gaze, not that it is accurate. If a tracker fails, this is reported
and its results on the 33 people are shown as numbers without conclusions. The same holds for WebGazer's
built-in setting and for the average of the trackers.

**Questions on the 33 people.** Averages and intervals over people, as before. Our tracker is compared with
each new one. These two pairs are the main ones, the pair of the two new trackers is second. The left half
and the sideways direction decide, the top half and the other direction are second.

- *8a. Error.* The error of the left share for each tracker, and its difference from our tracker in the
  same people. Clearly better if the 95% interval of the difference lies below zero, clearly worse if it
  lies above. With 33 people only a large gain can be found, so an interval that holds zero does not mean
  that two trackers are equally good. The difference from the average of the other people (question 2) is
  given for every tracker.
- *8b. Is there a lasting shift, and how large is it?* The number that decides is how far the lasting shift
  moves the border between the left and the right half, in cm of true gaze. It is the spread between people
  (standard deviation) of the sideways offset at the middle of the screen, once the scatter between a
  person's own pieces is taken out, divided by the tracker's average slope. Yes if the 95% interval lies above
  1 cm, no if it lies below, otherwise unclear. A border that is off by 1 cm changes a left share by about 3
  points in these recordings. Our tracker has 2.7 cm (1.8 to 3.5).

  Why this number: a tracker that pulls everything towards the centre gets a different average shift in every
  task even if its offset never changes, so the offset at the middle is used. A tracker that shows only half
  of every movement also shows only half of its offset, while its border is as far off as before, so the
  offset is divided by the slope. Pieces with a true left share between 5 and 95% count, from people with at
  least two of them (32 people).

  Two conditions. An answer counts only for a tracker that shows at least half of a sideways movement,
  because the division is unstable below that. And a no counts only if the average shift of the border over all
  people also has an interval between -1 and 1 cm, because a shift that everybody has in the same direction
  lasts just as long and does not show in the spread between people. If that interval lies wholly beyond 1 cm
  on one side, the tracker is said to have a lasting shift that is common to all people. The estimates of our
  tracker lie on average 1.2 cm (0.2 to 2.2) too far to the right, so its border lies that far to the left.

  In simulations with 32 people and six pieces each, a true spread of 1.8 cm gives a yes in 88% of the cases
  and one of 0.5 cm a no in 95%, if the shifts are normally distributed. If a few people have most of the
  shift, as with our tracker, a yes is rarer. These intervals hold the true size in about 88 to 92% of the
  cases, so they are somewhat too narrow. The part of the variation that lies between people and the error
  after taking away the shift of the person's other pieces are given next to it, without a rule.
- *8c. Do two trackers have the shift in the same people?* Rank correlation over people of the average
  offset at the middle. Yes, shared in part, if the interval lies above 0. No, not mainly shared, if it lies
  below 0.5. Otherwise unclear. If both hold, yes goes first. In simulations with 33 people this gives a no in 80% of the cases if the
  offsets have nothing in common, and a yes in 76% if their true correlation is 0.5 and in 93% if it is 0.6.
  All people count. The value without the four people with very large errors is only a description, because
  they were picked by our tracker's error. It is shown next to the value one would expect if both trackers
  had exactly the same offsets and their changes from piece to piece had nothing in common, given how steady
  each person's average is. Two checks: the correlation after correcting the eye tracker by its own offset at
  the clicked dots, and the correlation of the misses at the dots at the end, which need no eye tracker. The
  first check can change little, since the eye tracker's offset differs by only 0.4 cm between people. It also
  takes out the effect of people who look beside the dot they click. Second: do the two offsets also move
  together from piece to piece within a person?
- *8d. Length.* The error of the left share at 320 seconds, minus the error that the same misses give in
  random order, in the people who have both. If the interval lies above zero, more error is left after 320
  seconds than independent misses would leave. Our tracker has 4.9 points (2.8 to 7.7).
- *8e. A warning without an eye tracker.* If two trackers err in different people, a difference between
  their left shares could tell whose share is far off. Part of this comes for free. In these tasks people
  look left, so a low left share is a warning already with one tracker: how far a person's share lies below
  that of the others in the same tasks goes with the error of our tracker's share (rank correlation 0.67,
  0.33 to 0.90, calculated from the old results before any new tracker was seen). So the question is what
  the second tracker adds: the rank correlation over people between the difference and the error, with two
  numbers held constant that need one tracker only: how far a person's share lies below that of the others in
  the same tasks, and how far it lies from it in either direction. Yes if the interval lies above zero,
  otherwise "not shown". This is strict: a second tracker as good as ours with errors in other people would
  get a yes in only about a third of the cases, so "not shown" is a likely result and does not mean that the
  second tracker is useless. Both plain correlations
  are given as well. All shares used for the warning are taken over all time in which the webcam finds open
  eyes, because a webcam user does not know when an eye tracker would have seen the gaze on the screen.
- Also reported, as a description: the average of the gaze points of all trackers that passed the entry
  check, and the errors of our tracker's four worst people with the other trackers.

**How the answers are read, for each new tracker that passes the entry check.**

1. *8b yes:* this program has a lasting shift too, so the lasting shift is not a fault of our program alone.
   8c says where it sits. *8c yes:* in part in the same people, so part of it has a source that both share:
   the person, the camera, the seat, the clicks or the landmarks of MediaPipe. *8c no:* mainly in other
   people, so changing the program moves the shift. *8c unclear:* whether it sits in the same people stays
   open.
2. *8b no:* the lasting shift is small with this program, so a shift as large as ours can be avoided with these
   videos. If 8c is yes, the small rest sits in part in the same people as ours.
3. *8b unclear:* nothing is said about the size, and 8c is given as a description of who has the shift.
4. If one new tracker gets a yes and the other a no in 8b, both are reported, and the sentence is that the
   size of the lasting shift depends on the program. If one of them is unclear, each is read by itself, and
   nothing is said about a difference between them.
5. 8d is read alone. A drift within a session can also give a yes there, so 8d yes together with 8b no is no
   contradiction.
6. 8c says who has the shift, not how large it is.

A sentence about webcam trackers in general is written only if both new trackers pass the entry check and
get the same yes or the same no in 8b, and it says that three programs were tested.

**What would change the message of the paper.** A tracker that is clearly better in 8a and gets a no in 8b.
That would become the main news.

**Result of the choices and the entry check, 1 January 2027, 05:30** (`results/tracker_choices.json`; first
group, before any result of the new trackers on the 33 people). Chosen: eye pixels with ridge 0.1, network with
the point where the line of sight meets the plane of the webcam and ridge 0.3. Distance from the dots at the
end: our tracker 5.1 cm, eye pixels 5.3 cm, network 2.1 cm (12 people). The same rule would have chosen
ridge 1 for our tracker, the setting it has. All trackers passed the entry check:

| | Distance from left-out dots | Guess at the centre | Follows the gaze sideways (correlation) | Slope |
|---|---|---|---|---|
| Our tracker | 4.9 cm | 18.3 cm | 0.92 | 0.83 |
| Eye pixels | 5.6 cm | 18.3 cm | 0.90 | 1.00 |
| Eye pixels, WebGazer's setting | 5.5 cm | 18.3 cm | 0.90 | 1.01 |
| Network | 1.4 cm | 18.3 cm | 0.97 | 0.99 |

**Result on the 33 people, 1 January 2027, 12:50** (`results/trackers.json`; one run, 214 pieces). The rules
above, applied as they stand:

| | Our tracker | Eye pixels | Network |
|---|---|---|---|
| Error of the left share, points | 8.4 (5.5 to 11.7) | 9.6 (7.1 to 12.6) | 2.7 (2.0 to 3.6) |
| 8a: minus our tracker | | 1.2 (-2.3 to 4.4), no clear difference | -5.7 (-8.8 to -3.0), clearly better |
| 8b: lasting shift, cm | 2.7 (1.8 to 3.5), yes | 2.7 (1.8 to 3.4), yes | 0.92 (0.65 to 1.14), unclear |
| Average shift of the estimates over all people, cm | 1.2 (0.2 to 2.2) | 0.7 (-0.3 to 1.6) | 0.2 (-0.2 to 0.5) |
| 8c: same people as our tracker | | 0.00 (-0.39 to 0.38), no | 0.41 (0.04 to 0.70), yes |
| 8d: more error than independent misses leave, points | 4.9 (2.8 to 7.7), yes | 5.8 (3.0 to 9.0), yes | 1.5 (0.8 to 2.3), yes |
| 8e: what the tracker adds to the warning | | 0.17 (-0.30 to 0.55), not shown | 0.43 (-0.005 to 0.76), not shown |

- *Eye pixels:* rule 1. This program has a lasting shift too, so the lasting shift is not a fault of our
  program alone. It sits mainly in other people, so changing the program moves the shift.
- *Network:* rule 3. Nothing is said about the size of its lasting shift, because the interval holds 1 cm. The
  8c value is a description.
- Rule 4: one yes and one unclear, so each is read by itself and nothing is said about a difference in the
  lasting shift between them. No sentence about webcam trackers in general.
- The main-news rule needed a tracker that is clearly better in 8a and gets a no in 8b. The network is clearly
  better and its 8b is unclear, so the rule is not met. That its error is a third of ours stands by 8a and is
  reported in the abstract and the conclusion.

**Added after these answers, 1 January 2027** (`video_study/trackers_extra.py`, `results/trackers_extra.json`;
marked † in the paper, no rules). The network's gain does not rest on the position of the head. With its own
two angles alone, measured from the line between the face and the webcam (ridge 1, chosen in the same way on
the first group), its left error is 3.0 points (2.2 to 3.8), against 2.7 with the chosen form. With the
direction in the space of the webcam, the other planned form (called the two angles above), it is 5.8 (4.3 to
7.5). Our own program with the position of the head has 8.1 in place of 8.4. Also calculated: smaller areas,
the people with a shift within 1 cm, the eye tracker's own miss at the dots at the end, and the error with the
eye tracker corrected by its offset at the first dots.
