# One error for the whole session: webcam dwell time tested against an infrared eye tracker

**Sara Sajid Undre**

December 2026

## Abstract

Webcam eye tracking is often used to say what share of the time a person looked at one part of a page. Its accuracy is reported in centimetres or degrees, which does not tell a reader how far off such a share is. We compared the two directly. In a public dataset, 51 people read search results and wrote answers while a webcam and an infrared eye tracker recorded them at the same time. We fixed every choice on 15 people and then analysed the others once; 33 of the other 36 had usable data (214 stretches of reading or writing, 321 minutes in all).

The webcam's share of time in the left half of the screen was off by 8.4 percentage points on average (95% interval 5.5 to 11.7), and in the top half by 21.4 points (17.0 to 26.0). Three findings explain what can be done about it. First, recording for longer hardly helps. In the 23 people with enough data, the error fell only from 8.4 to 6.5 points between 10 and 320 seconds of gaze. Three quarters of the variation in the webcam's sideways shift lay between people, and a person kept much the same shift for the whole session. Second, an error bar that treats every gaze point as a new error is far too narrow: 154 of 214 such 95% bars missed the eye tracker's value. Bars built on one shared error per session missed 18 to 31. Third, neither the calibration nor a repeat of the calibration dots at the end solved the problem. The calibration did not tell whose error would be large, and adding the later dots changed the average error by 0.1 points (-2.0 to 2.7).

A webcam's dwell time should therefore be reported with an error bar for the session, and a long recording should not be taken as a sign of a precise one.

## 1. Introduction

Ordinary webcams can follow a person's gaze on a computer screen well enough to repeat known findings from the laboratory [1, 2, 3]. They cost nothing and work at home, so they are attractive for research on reading, shopping, learning and attention. A common result of such a study is a dwell time or dwell share: the person spent 70% of the time on the left side of the page.

How wrong can that number be? The usual measure of quality is the distance between the estimated and the true gaze point [4]. It does not translate into an error of the share. A gaze estimate that is 5 cm off does no harm in the middle of a large area and a lot of harm near its border. More important is how the error behaves over time. If every gaze point had its own random error, the errors would cancel out, and a minute of data would give a precise share. If the error is the same for the whole session, it never cancels, and more data only make a wrong number look certain.

### What is known

Studies of infrared eye trackers have shown that the size of an area and the accuracy of the tracker together decide how many gaze points land in the wrong area [5, 6, 7]. For webcams, Slim and colleagues recorded webcam and infrared gaze at the same time in five tasks. The automatic webcam method was less accurate in detecting short, subtle effects [1]. Two studies are closest to this one.

**Hawkins (2023)** wrote a program that turns a calibration log into an error distribution for gaze duration [8]. It creates random paths of gaze, adds to every gaze point an error drawn from the calibration, and counts how often the point still falls in the area. The method was tried on simulated calibration data. The paper does not compare its error distributions with a second eye tracker.

**Kosel and colleagues (2026, preprint)** had 77 people look at the same graphs once with a commercial webcam system and once with an infrared tracker, in separate sessions [9]. Differences between people did not agree between the two systems. By simulation, the authors traced this to an offset of about 3.7° that differs from person to person, and not to noise. They concluded that webcams are ready for questions about groups but not about single learners. They also named a possible repair: show targets at known places and subtract the offset. Their study had no targets, "so this correction remains to be tested".

### What this study adds

Here both trackers ran at the same moments, so the error of a share can be measured directly for each person and each stretch of time. This allows four things that we did not find in earlier work:

- the size of the error as a function of the length of the recording;
- a check of error bars for webcam dwell time against the eye tracker's value;
- a test of whether the calibration tells which person's error will be large;
- a test of whether showing the calibration dots again at the end repairs the shares.

## 2. Data

**Eye of the Typer** [10] is a public dataset of 51 people, 27 on a laptop and 24 on a desktop PC with a 24-inch screen. A webcam recorded them at 640 x 480 while a Tobii Pro X3-120 infrared eye tracker measured their gaze 120 times a second. Each person clicked on nine dots at the start. They then worked on four questions: they looked through a page of search results, opened pages, and wrote an answer. At the end they watched the nine dots again. In our test group a median of 17 minutes lay between the two sets of dots (9 to 30).

**Split.** Fifteen people were used for all choices. Two of them were the first files opened, and 13 were drawn at random within computer type. The other 36 were analysed once, after the choices had been written down and saved in the project's version history.[^plan]

**Unit.** A *piece* is one person, one question and one phase (reading or writing) with at least 20 seconds in which both trackers have a gaze point on the screen. The person is the unit of all averages: the pieces of a person are averaged first. Intervals are 95% intervals from resampling people.

**People left out.** Of the 15, one had an eye tracker that was about 4 cm off at the dots and one had no eye-tracker data during the tasks. Of the 36, three were left out before any webcam result was calculated: the eye tracker was off during the tasks (P_33), every task was shorter than 20 seconds (P_55), or the eye tracker was 7.9 cm off at the last dots (P_61). The limit was 3 cm. This leaves 33 people, 17 on laptops and 16 on PCs, with 214 pieces.

**How good is the reference?** At the dots the eye tracker was off by a median of 1.1 cm at the start and 1.2 cm at the end. The webcam's distance from the eye tracker during the tasks was 5.5 cm (4.7 to 6.5), about five times as much.

**Time.** The webcam's time stamps ran ahead of the eye tracker's by 0.43 seconds on laptops and 0.08 seconds on PCs. The lag was nearly the same for everyone with the same type of computer, on the dots and in the tasks, and was corrected with one value for each type.

## 3. Method

### 3.1 From a picture to a gaze point

The method is the one of the open program in this project. MediaPipe's face model finds 478 points on the face, including the irises [11]. Five numbers are taken from them: how far the iris sits across the eye and down the eye, how far the lids are open, and how far the head is turned sideways and up or down. A ridge regression [12] links these numbers to the screen. It is fitted on the nine dots alone, with the frames from 0.8 to 0.2 seconds before each click. The eye tracker plays no part in the calibration, because a real user does not have one.

The features and the strength of the ridge regression had been set earlier on another dataset, MPIIFaceGaze [13]. On ten people of that dataset who were not used for any choice, the method was off by 5.1 cm (4.5 to 5.7) or 5.6° (5.0 to 6.2). Nothing was changed for the present study.

### 3.2 Five kinds of error bar

All bars are meant to hold the true share 95% of the time.

1. **A new error at every point.** Each gaze point gets its own error, drawn from the misses of the person's calibration. This follows the idea of Hawkins [8], not the published program.
2. **One size.** The webcam's share plus or minus a fixed amount, the same for everybody.
3. **Same calibration error.** Many plausible calibrations are drawn, and the share is calculated with each. How far they differ is set by the average miss of the 15 people. This bar knows where on the screen a person's gaze was, but nothing about the quality of that person's calibration.
4. **Personal.** The same, with the person's own miss. It is measured by leaving out one dot at a time and predicting it from the others.
5. **Personal, scaled.** The same, stretched or shrunk by one factor.

In bars 3 to 5 the drawn error is shared by all gaze points of a session. The fixed amount in bar 2 and the factors in bars 3 and 5 are those with the best score on the 15 people.

Bars are compared by the interval score [14]: the width of the bar, plus a penalty of 40 times the distance by which it misses the truth. Lower is better. A very wide bar scores badly and so does a narrow bar that misses.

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

The guess in question 2 comes from the infrared tracker. It is a strong opponent, since a webcam user would not have it.

## 4. Results

### 4.1 The left half is usable, the top half is not

| Share of time in | Webcam's error | Guess: other people's average | Webcam minus guess |
|---|---|---|---|
| Left half | 8.4 (5.5 to 11.7) | 10.2 (8.4 to 12.5) | -1.8 (-5.6 to 2.0) |
| Top half | 21.4 (17.0 to 26.0) | 26.8 (23.6 to 30.4) | -5.4 (-10.7 to -0.1) |

*Errors in percentage points, with 95% intervals.*

From moment to moment the webcam followed the eye tracker closely across the screen (average correlation 0.90) and less closely down the screen (0.52). The errors of the shares were very uneven. In half of the pieces the left share was within 4.3 points, but in one piece out of ten it was off by more than 21 points. Four of the 33 people had an average error between 25 and 39 points.

At the dots, the webcam and the eye tracker were 3.7 cm (3.2°) apart at the start, where the calibration was made, and 6.3 cm (5.4°) apart at the end.

For the left half we could not show that the webcam beats the average of other people, neither overall nor in reading or writing alone. The webcam does carry information about the person: within each of the eight tasks, people with a larger left share on the eye tracker also had a larger one on the webcam (correlations from 0.52 to 0.90). For the top half the webcam was a little better than the guess, but an error of 21 points is too large for most uses.

![Share of time by eye tracker and webcam](../figures/dwell_agreement.png)

*Figure 1. Share of time in the left half and the top half of the screen. Each point is one person in one task. On the line, both trackers agree.*

### 4.2 Recording for longer hardly helps

For the 23 people with at least 320 seconds of data, the error of the left share was 8.4 points after 10 seconds and 6.5 points after 320 seconds, a change of -1.9 points (-2.6 to -1.3) for 32 times as much data.

To see what independent errors would do, we took each person's own scatter around the eye tracker, removed its average, and handed it out again to random moments. With these errors, 10 seconds gave 3.7 points and 320 seconds gave 1.5. The drop is about the same, 2.2 points. So length removes the scatter, which is the small part, and leaves the shared error, which is the large part.

![Error by length of recording](../figures/dwell_length.png)

*Figure 2. Error of the left share by length of the recording, for the same 23 people. Bands are 95% intervals.*

A look at the shifts supports this (this analysis was not planned). The average sideways shift of the webcam was calculated for every piece. Of the variation in these shifts, 75% (57 to 82) lay between people and only the rest between the pieces of the same person. Up and down it was 70% (33 to 84).

### 4.3 Error bars must treat the error as shared

| Left half | Bars that hold the truth | Average width | Interval score |
|---|---|---|---|
| A new error at every point | 30% (21 to 40) | 5 points | 2.67 |
| One size (26 points each way) | 91% (82 to 98) | 45 points | 0.87 |
| Same calibration error | 89% (81 to 96) | 40 points | 0.69 |
| Personal | 91% (84 to 97) | 36 points | 0.63 |
| Personal, scaled | 85% (77 to 92) | 28 points | 0.74 |

Bars built from a new error at every point are narrow and wrong. They held the truth for 60 of the 214 pieces. The bars with a shared error came much closer to 95%, and they had to be wide to do so. Which of the four shared kinds is best cannot be told from these data: against the one-size bar, the score of the personal bar was lower by 0.24 (-0.65 to 0.03) and that of the personal, scaled bar by 0.13 (-0.56 to 0.21).

![Two kinds of error bar](../figures/dwell_error_bars.png)

*Figure 3. The same 214 pieces with two kinds of 95% error bar, sorted by the eye tracker's value.*

### 4.4 The calibration does not tell whose error will be large

The personal, scaled bar was not better than the bar with the same calibration error for everybody (difference in score 0.05, -0.25 to 0.42). Over people, the size of the predicted error and the actual error were only loosely related (rank correlation 0.31, -0.05 to 0.62). By the rule set in advance, this is a no. For the top half the result was the same (score difference 0.17, -0.02 to 0.43; correlation 0.04, -0.34 to 0.41).

### 4.5 A group average is off in one direction

Averaged over people, the webcam put 5.3 points less of the time in the left half than the eye tracker did (-9.3 to -1.7). The direction was the same in all eight tasks, by 2 to 7 points. People looked left 76% of the time, so there were more gaze points on the left that an error could carry across the middle than on the right. Errors of this kind pull a share towards 50% and do not cancel over people. The top half shows the same pull more clearly (not planned): where the true share was below 50%, the webcam gave 11 points too much, and where it was above 80%, 19 points too little.

### 4.6 Dots at the end do not repair the shares

Twenty-nine people had dots at both ends. With the calibration fitted on both sets, the error of the left share went from 8.6 to 8.7 points, a change of 0.1 (-2.0 to 2.7). Subtracting the average shift seen at the end did not help either (1.7, -1.9 to 5.7). For the top half the change was -2.1 points (-4.5 to 0.2).

![Error with and without the dots at the end](../figures/dwell_repair.png)

*Figure 4. Error of the shares with the dots at the start only, and with both sets. Grey lines are people.*

Most people gained a little (20 of 29) and two lost a lot (13 and 27 points). The reason seems to be that the shift on the dots is not the shift during the tasks. Over people, the two were weakly related sideways (r = 0.38, 0.01 to 0.68) and not visibly related up and down (r = -0.07, -0.53 to 0.63). This comparison was not planned.

The first group had looked more promising. In its twelve people with dots at both ends, the later dots lowered the left error from 9.1 to 6.4 points (change -2.8, -6.3 to 0.2). It did not hold in the new people, which is why the split was made.

### 4.7 Time off the screen

The analysis covers the moments in which the eye tracker found the gaze on the screen. During 13% of the webcam's time in the tasks (9 to 19) the eye tracker had no gaze on the screen, for example while a person looked at the keyboard. The webcam still gave a gaze point, mostly in the lower half (76% of that time). A user without an eye tracker cannot see this, and it adds to the errors above.

## 5. Discussion

The results agree with the picture that Kosel and colleagues drew from simulation [9]: a webcam's main error is an offset that belongs to the person and the session. Measured at the same moments as an infrared tracker, this offset lasts through many minutes of work and dominates the error of a dwell share. Group averages were off too, in the direction of an even split. That fits their finding that the webcam showed the same pattern as the infrared tracker but a much weaker one. A group result from a webcam can be trusted for its direction more than for its size.

The repair by targets did not work here, and this needs care. Kosel and colleagues suggest targets within the task or just before it. Our dots came after the work, a median of 17 minutes after the first set, and people watched them in a different way than they read. Targets shown during the task may do better. What our data show is that one more round of dots at the end is not enough.

**What this means in practice**

- *Give one error for the session.* The number of gaze points says nothing about how certain a share is. An interval that shrinks with the square root of the number of points will be wrong most of the time.
- *Expect wide bars.* With this method, a left share from one person needs about 26 points in each direction. A measured 80% is then safely above one half, and a measured 70% is not.
- *Use the horizontal direction.* Place the areas to be compared side by side, far apart, and not one above the other.
- *Do not trust a good calibration as proof of a good session.* In these data it was not a reliable sign.
- *Compare with a simple guess.* If the average of other people does as well, the webcam has added little for this person.

**Limits.** This is one webcam method with nine calibration dots. Methods with a smaller offset will have smaller errors, although the logic of a shared error applies to them as well. The recordings come from one laboratory and from the screens and webcams of 2017. The tasks led people to look left and up most of the time, so shares near 50% are less well covered. The eye tracker has an error of its own, about a fifth of the webcam's. The screen was divided only into halves and quarters (error for quarters: 12.9 points, 10.7 to 15.3); smaller areas will do worse. With 33 people, moderate relations between calibration and error cannot be excluded, as the interval of -0.05 to 0.62 shows.

## 6. Conclusion

A webcam follows the gaze well from moment to moment and still gets the dwell time wrong, because it is off by the same amount all session long. More recording does not remove this error, the calibration does not reveal it, and one more round of dots at the end does not repair it. An honest error bar has to treat it as one error for the whole session.

## Data and code

The dataset is available from its authors at [webgazer.cs.brown.edu/data](https://webgazer.cs.brown.edu/data/). The program, the plan with all changes, the code of the analysis and the results are in the project folder: `paper/STUDY_PLAN.md`, `video_study/`, `results/dwell_test.json` (planned) and `results/dwell_extra.json` (not planned). No picture and no gaze data of any person are included.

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

[^plan]: The plan was changed three times before the 36 people were analysed. After two people of the first group had been seen, questions 4 and 5 and two kinds of error bar were added; after three, question 6. After the results of the whole first group, the rule for the size of the bars was changed and the main comparisons were fixed. `paper/STUDY_PLAN.md` lists each change and its reason.
