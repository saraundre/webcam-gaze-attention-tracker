# A lasting error: webcam dwell time tested against an infrared eye tracker

**Sara Sajid Undre**

December 2026

## Abstract

Webcam eye tracking is often used to say what share of the time a person looked at one part of a page. Its accuracy is reported in centimetres or degrees, which does not tell a reader how far off such a share is. We compared the two directly. In a public dataset, 51 people read search results and wrote answers while a webcam and an infrared eye tracker recorded them at the same time. We fixed our choices on 15 people before we analysed the others; 33 of the other 36 had usable data (214 stretches of reading or writing, 321 minutes in all).

The webcam's share of time in the left half of the screen was off by 8.4 percentage points on average (95% interval 5.5 to 11.7), and in the top half by 21.4 points (17.0 to 26.0). The errors were uneven: for the left half the median person was off by 4.9 points, and four people were off by 25 to 39. More than half of the average left error was a sideways shift that a person kept through the session; without those four people it was about two fifths. Recording for longer removed only part of the error: from 10 to 320 seconds it fell by 1.9 points, about a quarter, in the 23 people with enough data. A 95% error bar that treats every gaze point as a new error was far too narrow and missed the eye tracker's value in 154 of 214 cases. A bar of 26 points in each direction for everybody missed 18, and 17 of these came from the four people with very large errors.

Two possible remedies did not clearly help. We could not show that the calibration tells whose error will be large. Showing the calibration dots again at the end changed the average error by -0.8 points (-2.3 to 0.7). There is room for a better repair: when each person's shift was taken away with the help of the eye tracker, the error fell to 3.7 points. Dwell time from a webcam should be reported with an error bar for the session, and a long recording should not be taken as a sign of a precise one.

## 1. Introduction

Ordinary webcams can follow a person's gaze on a computer screen well enough to repeat known findings from the laboratory [1, 2, 3]. They cost nothing and work at home, so they are attractive for research on reading, shopping, learning and attention. A common result of such a study is a dwell time or dwell share: the person spent 70% of the time on the left side of the page.

How wrong can that number be? The usual measure of quality is the distance between the estimated and the true gaze point [4]. It does not translate into an error of the share. A gaze estimate that is 5 cm off does no harm in the middle of a large area and a lot of harm near its border. More important is how the error behaves over time. If every gaze point had its own random error, the errors would cancel out, and a minute of data would give a precise share. If part of the error stays the same for the whole session, that part never cancels, and more data only make a wrong number look certain.

### What is known

Studies of infrared eye trackers have shown that the size of an area and the accuracy of the tracker together decide how many gaze points land in the wrong area [5, 6, 7].

Several studies recorded webcam and infrared gaze at the same moments. Kaduk and colleagues found an accuracy of 1.4° for a commercial webcam system and correlations of about 80 to 90% between the gaze points of the two trackers [15]. Slim and colleagues found the automatic webcam method less accurate in detecting short, subtle effects [1]. Mathema and colleagues report high agreement between a webcam and an infrared tracker in 38 people, with dwell time among their measures [16].

Other studies had no second eye tracker running alongside. Pavan and colleagues asked, on three public datasets of pictures, whether a model's own uncertainty shows for which user a webcam is unreliable. They found a partial relation whose interval included zero [17]. Their measure was the gaze angle, not dwell time. Belopolsky and Perdreau tested their commercial webcam system on 505 people and found an average accuracy of 2.4 cm, which became 0.6 cm worse after a three-minute task with head movements [19]. They name a recording together with a laboratory eye tracker as an important next step.

The dataset used here has been analysed before for the distance between the estimated and the true gaze point. That distance grew between the first and the last dots of the session, for the program WebGazer [10, 18] and for a newer method [18].

Two studies are closest to this one.

**Hawkins (2023)** wrote a program that turns a calibration log into an error distribution for gaze duration [8]. It creates random paths of gaze, adds to every gaze point an error drawn from the calibration near that place, counts how often the point still falls in the area, and turns the result round with Bayes' rule. The method was tried on simulated calibration data, including data with a constant bias. The paper does not compare its error distributions with a second eye tracker.

**Kosel and colleagues (2026, preprint)** had 77 people look at the same graphs once with a commercial webcam system and once with an infrared tracker, in separate sessions [9]. Differences between people did not agree between the two systems. From the average gaze positions the authors estimated an offset of about 3.7° that differs from person to person. In a simulation, an offset of this size was enough to explain the disagreement, and noise was not. A correction without targets failed. They concluded that webcams are ready for questions about groups but not about single learners, and named a possible repair: show targets at known places and subtract the offset. Their study had no targets, "so this correction remains to be tested".

### What this study adds

Here both trackers ran at the same moments, so the error of a share can be measured directly for each person and each stretch of time. We found no earlier study that reports, for dwell time from a webcam,

- how the error changes with the length of the recording;
- whether error bars hold the value of a second eye tracker;
- whether the calibration tells which person's share will be far off;
- whether showing the calibration dots again at the end repairs the shares.

## 2. Data

**Eye of the Typer** [10] is a public dataset of 51 people, 27 on a laptop and 24 on a desktop PC with a 24-inch screen. A webcam recorded them at 640 x 480 while a Tobii Pro X3-120 infrared eye tracker measured their gaze 120 times a second. Each person clicked on nine dots at the start. They then worked on four questions: they looked through a page of search results, opened pages, and wrote an answer. At the end they watched the nine dots again. In our test group a median of 17 minutes lay between the two sets of dots (9 to 30).

**Split.** Fifteen people were used for all choices. Two of them were the first files opened, and 13 were drawn at random within computer type. The other 36 were analysed after the choices had been written down and saved in the project's version history.[^plan] Results marked † come from analyses that were added after the main results were known.

**Unit.** A *piece* is one person, one question and one phase (reading or writing) with at least 20 seconds in which both trackers have a gaze point on the screen. The person is the unit of all averages: the pieces of a person are averaged first. Intervals are 95% intervals from resampling people.

**People left out.** Of the 15, one had an eye tracker with an error of about 4 cm at the dots and one had no eye-tracker data during the tasks. Of the 36, three were left out before any webcam result was calculated: the eye tracker did not record during the tasks (P_33), every task was shorter than 20 seconds (P_55), or the eye tracker had an error of 7.9 cm at the last dots (P_61). The limit was 3 cm. This leaves 33 people, 17 on laptops and 16 on PCs, with 214 pieces.

**How good is the reference?** The eye tracker's own error at the dots was 1.1 cm at the start and 1.2 cm at the end (medians). On the same dots at the end the webcam was off by 5.1 cm† (median), about four times as much. During the tasks the webcam's point was on average 5.5 cm (4.7 to 6.5) from the eye tracker's. The eye tracker is not the source of the lasting shift reported below. Its own sideways offset at the first dots was -0.1 cm (-0.2 to 0.04), differed little between people (standard deviation 0.4 cm, against 2.6 cm for the webcam's shift in the tasks) and was unrelated to the webcam's shift (r = -0.09, -0.48 to 0.31).†

**Time.** The webcam's time stamps were too early compared with the eye tracker's, by 0.43 seconds on laptops and 0.08 seconds on PCs. This was measured on the first group and corrected with one value for each type of computer. The lag was nearly the same for everyone with the same type of computer, on the dots and in the tasks.

## 3. Method

### 3.1 From a picture to a gaze point

The method is the one of the open program in this project. MediaPipe's face model finds 478 points on the face, including the irises [11]. Five numbers are taken from them: how far the iris sits across the eye and down the eye, how far the lids are open, and how far the head is turned sideways and up or down. A ridge regression [12] links these numbers to the screen. It is fitted on the nine dots alone, with the frames from 0.8 to 0.2 seconds before each click. Eight of the 33 people, all on PCs, have only eight dots: the last click, at the bottom right, was not saved. The eye tracker is not used to fit the calibration, because a real user does not have one. It was used to correct the time stamps, to set the sizes of the error bars on the first group, and to decide which people and which moments count.

The features and the strength of the ridge regression had been set earlier on another dataset, MPIIFaceGaze [13]. On ten people of that dataset who were not used for any choice, the error with nine calibration points was 5.7 cm (4.9 to 6.4) or 6.2° (5.5 to 7.0). The features and the strength were kept. The program's smoothing over five frames was not used here.

### 3.2 Five kinds of error bar

All bars are meant to hold the true share 95% of the time.

1. **A new error at every point.** Each gaze point gets its own error, drawn from the misses of the person's calibration. This is the simplest form of the idea in [8]. It has none of the refinements of the published program and is not a test of it.
2. **One size.** The webcam's share plus or minus a fixed amount, the same for everybody.
3. **Same calibration error.** Many plausible calibrations are drawn, and the share is calculated with each. How far they differ is set by the average miss of the 13 usable people of the first group. This bar knows where on the screen a person's gaze was, but nothing about the quality of that person's calibration.
4. **Personal.** The same, with the person's own miss. It is measured by leaving out one dot at a time and predicting it from the others.
5. **Personal, scaled.** The same, stretched or shrunk by one factor.

In bars 3 to 5 the drawn error is shared by all gaze points of a session. The fixed amount in bar 2 and the factors in bars 3 and 5 are those with the best score on the same 13 people. They were not chosen to hold the truth in exactly 95% of the cases. Every bar was widened by one percentage point on each side, the rounding of a reported share, and cut at 0 and 100%.

Bars are compared by the interval score [14]: the width of the bar, plus a penalty of 40 times the distance by which it misses the truth, both in percentage points. Lower is better. A very wide bar scores badly and so does a narrow bar that misses.

### 3.3 Questions and main comparisons

One comparison was named in advance as the main one for each question, always on the left half of the screen.

| Question | Main comparison |
|---|---|
| 1. How far off is the webcam's share? | Difference from the eye tracker, without sign |
| 2. Is it better than a good guess? | Webcam's error minus the error of the average of the other people in the same task |
| 3. Does the calibration tell whose error will be large? | Score of the personal, scaled bar minus the score of the bar with the same calibration error for everybody |
| 4. Does a longer recording help? | Error for stretches of 10 to 320 seconds |
| 5. Is a group average safe? | Webcam's share minus the eye tracker's, with its sign |
| 6. Do dots at the end repair the shares? | Change of the error when the calibration uses both sets of dots |

The guess in question 2 comes from the infrared tracker. It is a strong opponent, since a webcam user would not have it. The second guess is an equal split, 50% for each half.

## 4. Results

### 4.1 Off by 8 points left to right, by 21 points top to bottom

| Share of time in | Webcam's error | Guess: other people's average | Webcam minus guess |
|---|---|---|---|
| Left half | 8.4 (5.5 to 11.7) | 10.2 (8.4 to 12.5) | -1.8 (-5.6 to 2.0) |
| Top half | 21.4 (17.0 to 26.0) | 26.8 (23.6 to 30.4) | -5.4 (-10.7 to -0.1) |

*Errors in percentage points, with 95% intervals.*

From moment to moment the webcam followed the eye tracker closely across the screen (average correlation 0.90) and less closely down the screen (0.52).† The errors of the shares were very uneven. The median person's left error was 4.9 points. Four of the 33 people had an average error between 25 and 39 points, and the next one was at 16. In half of the pieces the left share was within 4.3 points, but in one piece out of ten it was off by more than 21 points.† Section 4.8 shows which results rest on the four people.

For the left half we could not show that the webcam beats the average of other people, neither overall nor in reading or writing alone. The few large errors weigh heavily here: for 24 of the 33 people the webcam was the closer of the two.† It clearly beats an equal split of the time, by 18.4 points (14.2 to 22.6). It also carries information about the person. Within each of the eight tasks, people with a larger left share on the eye tracker also tended to have a larger one on the webcam (rank correlations from 0.53 to 0.89).† For the top half the webcam was only just better than the average of other people, and in the first group it was not better at all (1.3 points worse, from 6.2 better to 9.6 worse).

The distance between the estimated and the true point grew during the session, as others found with this dataset [10, 18]. It was 4.4 cm (3.9 to 5.0) for dots left out of the calibration at the start and 5.9 cm (5.0 to 6.9) for the dots at the end.† Measured against the eye tracker, the error during the dots at the end was 6.3 cm (5.4 to 7.2). The authors of the dataset report 12.2 cm for the program WebGazer in the same part of the session [10]. The people included, the correction of the time stamps and the way of averaging differ, so this comparison is rough. It suggests that the method used here is not an unusually poor one.

![Share of time by eye tracker and webcam](../figures/dwell_agreement.png)

*Figure 1. Share of time in the left half and the top half of the screen. The columns show reading and writing. Each point is one person in one task. On the line, both trackers agree.*

### 4.2 Recording for longer removes only part of the error

For the 23 people with at least 320 seconds of data, the error of the left share was 8.4 points after 10 seconds and 6.5 points after 320 seconds, a change of -1.9 points (-2.6 to -1.3†). It fell by about a quarter for 32 times as much data, and it was still falling slowly at the end. These 23 people did somewhat better than the whole group, because only one of the four with very large errors is among them. Over everybody the error was 9.8 points at 10 seconds (33 people) and 9.3 points at 160 seconds (31 people).

What stays is mostly a shift that belongs to the person. Three looks at the data support this.†

- *Taking the shift away.* For each piece we took the average shift between webcam and eye tracker in the person's other pieces and subtracted it. The error of the left share fell from 8.4 to 3.7 points (3.0 to 4.5). A webcam user cannot do this, since it needs the eye tracker. It shows how much of the error is a lasting shift.
- *Length without the shift.* With each person's average shift removed, the error fell from 5.5 points at 10 seconds to 2.5 at 320 seconds, by more than half (Figure 2). Here the shift was measured on the same data. In the 14 people with enough data to take it only from other parts of the session, the result was the same: 5.3 points at 10 seconds and 2.5 at 320.
- *Between and within people.* Of the variation in the sideways shift between pieces, 75% (57 to 82) lay between people. A regression can also pull all estimates towards the centre, which would look like a shift without moving any point across the middle. Counting only the offset at the middle of the screen gave nearly the same number, 72% (53 to 85).

The shift is lasting but not constant. Within a person it varied over a range of 3.1 cm (median) between pieces. For the top half the shift belongs to the person to a similar degree (70%, 33 to 84), but it is a smaller part of the problem: taking it away left an error of 16.0 points (13.2 to 19.0) out of 21.4.†

![Error by length of recording](../figures/dwell_length.png)

*Figure 2. Error of the left share by length of the recording, for the same 23 people. Blue: as measured. Orange†: after subtracting each person's average shift. Grey: the same errors, also put in random order, so that errors close in time are no longer alike. Bands are 95% intervals.*

### 4.3 Error bars must treat the error as shared

| Left half | Bars that hold the truth | Average width | Interval score |
|---|---|---|---|
| A new error at every point | 30% (21 to 40) | 5 points | 267 |
| The same, centred on the webcam's share† | 41% (33 to 51) | 5 points | 254 |
| One size (26 points each way) | 91% (82 to 98) | 45 points | 87 |
| Same calibration error | 89% (81 to 96) | 40 points | 69 |
| Personal | 91% (84 to 97) | 36 points | 63 |
| Personal, scaled | 85% (77 to 92) | 28 points | 74 |

Bars built from a new error at every point missed the truth in 154 of 214 pieces. New errors added to estimates that already contain errors also move the share towards 50%, which puts the bar in the wrong place. So we also centred the same bars on the webcam's share, to judge only their width. They still missed 129.†

The bars with a shared error held the truth far more often, in 85 to 91% of the cases, and they had to be wide to do so. Which of the four is best cannot be told from these data: against the one-size bar, the score of the personal bar was lower by 24 (65 lower to 3 higher) and that of the personal, scaled bar by 13 (56 lower to 21 higher).

The misses are not spread evenly over people. Of the 18 misses of the one-size bar, 17 belong to the four people with very large errors, who have 23 pieces. For the other 29 people it missed 1 piece of 191.† So "nine out of ten" is not a risk that everybody shares. The bar holds nearly always for most people and fails most of the time for a few.

For the top half no bar was useful. The one-size bar held the truth in 98% of cases with an average width of 90 points out of 100. The personal bars were narrower, missed more often and scored worse than the one-size bar (by 69 points, 19 to 130, and scaled by 29 points, 1 to 66).

![Two kinds of error bar](../figures/dwell_error_bars.png)

*Figure 3. The same 214 pieces with two kinds of 95% error bar, sorted by the eye tracker's value. Left: a new error at every point, centred on the webcam's share.† Right: personal, scaled, the bar with the most misses of the four with a shared error.*

### 4.4 We could not show that the calibration tells whose error will be large

The personal, scaled bar was not better than the bar with the same calibration error for everybody (difference in score 5, from 25 lower to 42 higher). Over people, the size of the predicted error and the actual error were only loosely related (rank correlation 0.31, -0.05 to 0.62). By the rule set in advance this is a no, although a moderate relation remains possible. For the top half the result was the same (17 higher, from 2 lower to 43 higher; correlation 0.04, -0.34 to 0.41).

### 4.5 A group average is off as well

Averaged over people, the webcam put 5.3 points less of the time in the left half than the eye tracker did (-9.3 to -1.7). The direction was the same in all eight tasks, by 2 to 7 points, but these are the same people each time. For the top half the difference was -3.4 points (-11.1 to 4.8). A good part of the left difference comes from the four people with very large errors. The median person's difference was -3.1 points, and without the four the average was -1.7 (-3.8 to 0.3).†

One likely reason is that the shifts of different people do not cancel completely. On average the webcam's estimate lay 1.5 cm (0.7 to 2.4) too far to the right.† Part of this is the regression's pull towards the centre. At the middle of the screen, the place that decides a left share, the offset was 1.0 cm (0.2 to 1.8) on average and 0.6 cm for the median person.† We do not know where the common part comes from.

### 4.6 Dots at the end bring no clear gain

Twenty-nine people had dots at both ends. With the calibration fitted on both sets, the error of the left share went from 8.6 to 7.8 points, a change of -0.8 (-2.3 to 0.7). For the top half the change was -2.1 points (-4.5 to 0.2). Subtracting the average shift seen at the end did not help either (left: 1.2, -2.2 to 4.8).

![Error with and without the dots at the end](../figures/dwell_repair.png)

*Figure 4. Error of the shares with the dots at the start only, and with both sets. Grey lines are people. Blue is their average with its 95% interval.*

Twenty of the 29 people gained, most of them a little, and one lost 13 points.† The shift seen on the dots at the end was only partly the shift during the tasks (r = 0.45, 0.12 to 0.69, for the sideways offset at the middle of the screen, and 0.38, 0.00 to 0.69, for the average sideways shift).†

The second set of dots may be more useful for the error bar than for the share. With both sets, the personal, scaled bar beat a one-size bar on the left half (score 27 lower, 8 to 55 lower), and the predicted and the actual error of a person were related (rank correlation 0.64, 0.29 to 0.87†). This was not one of the main comparisons. The bar was compared only with the one-size bar, so it is open whether the person's dots or the places the person looked at made the difference. The misses on the dots alone were again only loosely related to the error (0.31, -0.12 to 0.66).† It needs a test on new people.

The first group had looked more promising. In its twelve people with dots at both ends, the later dots lowered the left error from 9.1 to 6.3 points (change -2.8, -6.4 to 0.2). The gain in the new people was much smaller.

*A correction.* The first run gave a change of 0.1 points (-2.0 to 2.7) in place of -0.8. In one person's file the log of the dots has a gap, and the code took frames of the next dot as well. This was found in a check after the run and corrected. No result outside this section changed.

### 4.7 Time off the screen

The analysis covers the moments in which the eye tracker found the gaze on the screen. During 13% of the webcam's time in the tasks (9 to 19) it did not, because the person looked away, for example at the keyboard, or because the eye tracker lost the eyes. The webcam still gave a gaze point, mostly in the lower half (76% of that time).† A user without an eye tracker cannot see this, and it can add to the errors above.

### 4.8 What rests on four people

Four of the 33 people had left errors of 25 to 39 points. In all four the webcam followed the gaze well from moment to moment (correlations from 0.83 to 0.94) but lay 4 to 9 cm to one side. The table repeats the main results for the left half without them. They were picked by their result, so the last column is not an estimate for a new group. It shows what the averages rest on.†

| Left half | All 33 people | Without the four |
|---|---|---|
| Webcam's error | 8.4 (5.5 to 11.7) | 5.3 (4.0 to 6.7) |
| Error after taking away the shift of the person's other pieces | 3.7 (3.0 to 4.5) | 3.2 (2.6 to 3.8) |
| Part of the variation in the shift that lies between people | 75% (57 to 82) | 59% (36 to 75) |
| Webcam minus eye tracker, with its sign | -5.3 (-9.3 to -1.7) | -1.7 (-3.8 to 0.3) |
| Pieces missed by the one-size bar | 18 of 214 | 1 of 191 |

The lasting shift is there without them, in a weaker form. It then makes up about two fifths of the average error, and with them more than half. The error of the group average is no longer clear without them.

## 5. Discussion

The results support the picture that Kosel and colleagues drew from separate sessions and simulation [9]: an offset that belongs to the person does more harm to dwell time than noise. Measured at the same moments as an infrared tracker, the sideways part of this offset lasts through many minutes of work and makes up more than half of the average error of a left share. For most people this means a left share that is off by a few points. For a few it makes the share misleading. Up and down, the errors are larger, and taking the shift away helps less.

Group averages were off too, although much of this rests on four people. Kosel and colleagues found the same pattern in the group with the webcam as with the infrared tracker, but a much weaker one, and in their simulation offsets that differ between people were enough to produce this. A shift that people have in common, as in our data, would come on top of that. It moves the average of the group to one side.

The repair by targets brought no clear gain here, and this needs care. Kosel and colleagues suggest targets within the task or just before it. Our dots came after the work, a median of 17 minutes after the first set, and people watched them in a different way than they read. Taking the lasting shift away with the eye tracker cut the error to 3.7 points, so there is room for a better repair. Targets during the task are the next thing to test. Mouse clicks could serve as such targets, because people tend to look at what they click. In our first group, however, the gaze just before a click lay on average 1.0 cm to its left. This was just over the limit we had set in advance, so we did not try the repair. A study that does will have to allow for it.

**What this means in practice**

- *Give one error for the session.* The number of gaze points says little about how certain a share is. An interval that shrinks with the square root of the number of points will be too narrow.
- *Expect wide bars.* With this method, 26 points in each direction held the left share nearly always for 29 people and mostly failed for four, and we could not show that the calibration tells beforehand who they are. The left share of one person can tell "nearly always left" from "half and half", and little more.
- *Compare areas side by side,* and not one above the other.
- *Do not take a good calibration as proof of a good session.*
- *Report a simple guess next to it,* such as the average of other people in the same task, so that readers can see what the webcam adds.

**Limits.** This is one webcam method with nine calibration dots. Newer methods report smaller distances from the true point [15, 19]. Whether their errors last as long has to be measured for each of them. Four of the 33 people weigh heavily in the averages (section 4.8). The recordings come from one laboratory and from the screens and webcams of 2017. The tasks led people to look left and up most of the time, so shares below 50% are rare for the left half. The eye tracker has an error of its own, about a quarter of the webcam's. The screen was divided only into halves and quarters (error for quarters: 12.9 points, 10.7 to 15.3). Smaller areas were not tested. The question about the calibration rests on 33 people, too few to exclude a moderate relation. Several explanations above come from analyses made after the main results were known. They are marked †.

## 6. Conclusion

A webcam can follow the gaze well from moment to moment and still get the dwell time wrong, because a sideways shift stays with the person through the session. For most people the shift was small, and for four of 33 it was large enough to spoil the result. More recording removes only the smaller part of this error, and in these data neither the calibration nor one more round of dots at the end was a clear remedy. An honest error bar for a webcam's dwell time has to treat the shift as one error for the whole session.

## Data and code

The dataset is available from its authors at [webgazer.cs.brown.edu/data](https://webgazer.cs.brown.edu/data/). The program, the plan with all changes, the code of the analysis and the results are in the project folder: `paper/STUDY_PLAN.md`, `video_study/`, `results/dwell_test.json` (planned), `results/dwell_extra.json` (marked † here) and `results/click_check.json`. No picture and no gaze data of any person are included.

## References

1. Slim, M. S., Kandel, M., Yacovone, A., & Snedeker, J. (2024). Webcams as windows to the mind? A direct comparison between in-lab and web-based eye-tracking methods. *Open Mind, 8*, 1369-1424. [doi.org/10.1162/opmi_a_00171](https://doi.org/10.1162/opmi_a_00171)
2. Semmelmann, K., & Weigelt, S. (2018). Online webcam-based eye tracking in cognitive science: A first look. *Behavior Research Methods, 50*(2), 451-465. [doi.org/10.3758/s13428-017-0913-7](https://doi.org/10.3758/s13428-017-0913-7)
3. Yang, X., & Krajbich, I. (2021). Webcam-based online eye-tracking for behavioral research. *Judgment and Decision Making, 16*(6), 1485-1505. [doi.org/10.1017/s1930297500008512](https://doi.org/10.1017/s1930297500008512)
4. Holmqvist, K., Nyström, M., & Mulvey, F. (2012). Eye tracker data quality: What it is and how to measure it. *Proceedings of the Symposium on Eye Tracking Research and Applications*, 45-52. [doi.org/10.1145/2168556.2168563](https://doi.org/10.1145/2168556.2168563)
5. Orquin, J. L., Ashby, N. J. S., & Clarke, A. D. F. (2016). Areas of interest as a signal detection problem in behavioral eye-tracking research. *Journal of Behavioral Decision Making, 29*(2-3), 103-115. [doi.org/10.1002/bdm.1867](https://doi.org/10.1002/bdm.1867)
6. Vehlen, A., Standard, W., & Domes, G. (2022). How to choose the size of facial areas of interest in interactive eye tracking. *PLOS ONE, 17*(2), e0263594. [doi.org/10.1371/journal.pone.0263594](https://doi.org/10.1371/journal.pone.0263594)
7. Orquin, J. L., & Holmqvist, K. (2018). Threats to the validity of eye-movement research in psychology. *Behavior Research Methods, 50*(4), 1645-1656. [doi.org/10.3758/s13428-017-0998-z](https://doi.org/10.3758/s13428-017-0998-z)
8. Hawkins, J. (2023). Estimating gaze duration error from eye tracking data. *Proceedings of the 2023 5th International Conference on Image, Video and Signal Processing*, 70-75. [doi.org/10.1145/3591156.3591166](https://doi.org/10.1145/3591156.3591166). Text read in the author's public project: [github.com/playground-xyz/gazerr](https://github.com/playground-xyz/gazerr)
9. Kosel, C., Ruf, V., Kuhn, J., Hartmann, C., & Seidel, T. (2026). How accurate is webcam-based eye tracking for graph interpretation research? Area-of-interest measures in the laboratory and at home. *Preprint, PsyArXiv.* [doi.org/10.31234/osf.io/pbzqt_v1](https://doi.org/10.31234/osf.io/pbzqt_v1)
10. Papoutsaki, A., Gokaslan, A., Tompkin, J., He, Y., & Huang, J. (2018). The eye of the typer: A benchmark and analysis of gaze behavior during typing. *Proceedings of the 2018 ACM Symposium on Eye Tracking Research & Applications*, 1-9. [doi.org/10.1145/3204493.3204552](https://doi.org/10.1145/3204493.3204552)
11. Grishchenko, I., Ablavatski, A., Kartynnik, Y., Raveendran, K., & Grundmann, M. (2020). Attention mesh: High-fidelity face mesh prediction in real-time. *arXiv.* [arxiv.org/abs/2006.10962](https://arxiv.org/abs/2006.10962)
12. Hoerl, A. E., & Kennard, R. W. (1970). Ridge regression: Biased estimation for nonorthogonal problems. *Technometrics, 12*(1), 55-67. [doi.org/10.1080/00401706.1970.10488634](https://doi.org/10.1080/00401706.1970.10488634)
13. Zhang, X., Sugano, Y., Fritz, M., & Bulling, A. (2017). It's written all over your face: Full-face appearance-based gaze estimation. *IEEE Conference on Computer Vision and Pattern Recognition Workshops*, 2299-2308. [doi.org/10.1109/CVPRW.2017.284](https://doi.org/10.1109/CVPRW.2017.284)
14. Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association, 102*(477), 359-378. [doi.org/10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437)
15. Kaduk, T., Goeke, C., Finger, H., & König, P. (2024). Webcam eye tracking close to laboratory standards: Comparing a new webcam-based system and the EyeLink 1000. *Behavior Research Methods, 56*(5), 5002-5022. [doi.org/10.3758/s13428-023-02237-8](https://doi.org/10.3758/s13428-023-02237-8)
16. Mathema, R., Kuriakose, B., Lind, P. G., Nav, S. M., & Lencastre e Silva, P. (2026). Validation of webcam-based eye-tracking for clinically relevant paradigms: Saccade, attention bias, and free-viewing tasks. *Intelligence-Based Medicine, 14*, 100384. [doi.org/10.1016/j.ibmed.2026.100384](https://doi.org/10.1016/j.ibmed.2026.100384)
17. Pavan, K., Asahara, S., Ganapathy, N., & Sugimori, H. (2026). Auditing per-user reliability in webcam-based gaze estimation: Subject- and pose-stratified analysis with an exploratory multi-criteria decision scaffold. *Applied Sciences, 16*, 7630. [doi.org/10.3390/app16157630](https://doi.org/10.3390/app16157630)
18. Davalos, E., Zhang, Y., Srivastava, N., Thatigotla, Y., Salas, J. A., McFadden, S., Cho, S.-J., Goodwin, A., TS, A., & Biswas, G. (2025). WebEyeTrack: Scalable eye-tracking for the browser via on-device few-shot personalization. *arXiv.* [arxiv.org/abs/2508.19544](https://arxiv.org/abs/2508.19544)
19. Belopolsky, A. V., & Perdreau, F. (2026). How well does webcam eye tracking work "in the wild"? A large-scale validation of Chiasm and a comparison with WebGazer. *arXiv.* [arxiv.org/abs/2611.04946](https://arxiv.org/abs/2611.04946)

[^plan]: The plan was changed before the 36 people were analysed. After two people of the first group had been seen, questions 4 and 5 and two kinds of error bar were added; after three, question 6. After the results of the whole first group, four things were set: the rule for the size of the bars, the extra percentage point on each side, one time correction for each type of computer, and the main comparisons. For question 3 the main comparison became the bar with the same calibration error for everybody, in place of the one-size bar, because it is the stricter test of the calibration. A third planned way to use the dots at the end, subtracting the shift gradually over time, was not calculated. The analysis of the 36 people was run three times: first in full, then to add the degrees for two people whose distance from the screen was not recorded, and then after an error in the code was corrected (section 4.6). Later a question about mouse clicks was added and dropped after a check on the first group (section 5). `paper/STUDY_PLAN.md` lists the changes and their reasons.
