# A lasting error: webcam dwell time tested against an infrared eye tracker

**Sara Sajid Undre**

January 2027

## Abstract

Webcam eye tracking is often used to say what share of the time a person looked at one part of a page, the dwell share. Its accuracy is reported in centimetres or degrees, which does not tell a reader how far off such a share is. We measured this error against an infrared eye tracker for three kinds of webcam tracker on the same videos.

In a public dataset, 51 people read search results and wrote answers while a webcam and the infrared eye tracker recorded them at the same time. Each webcam tracker was set up for each person with nine dots at known places, the calibration. We fixed our choices on 15 people before we analysed the others; 33 of the other 36 had usable data (214 pieces of reading or writing, 321 minutes in all).

How far off the share was depended on the program. For the left half of the screen, our own open program was off by 8.4 percentage points on average (95% interval 5.5 to 11.7). A tracker that learns from the pixels of the eyes, as the program WebGazer does, was off by 9.6 (7.1 to 12.6), which is not clearly different. UniGaze, a public neural network that reads the whole face, was off by 2.7 points (2.0 to 3.6) when it was combined with the position of the head. For the top half, our program was off by 21.4 points (17.0 to 26.0) and the network by 13.7 (8.5 to 20.1).

With our program the median person's left share was off by 4.9 points, and four people were off by 25 to 39. More than half of the average left error was a sideways shift that a person kept through the session; without those four people it was about two fifths. The eye pixels had such a shift too, but mainly in other people. For the network it stayed open whether its shift matters. From 10 to 320 seconds of recording the left error of our program fell by only about a quarter, in the 23 people with enough data. A 95% error bar that treats every gaze point as a new error missed the eye tracker's value in 154 of 214 cases. We could not show that the calibration tells whose error will be large, or that showing the dots again at the end repairs the share.

Dwell time from a webcam should be reported with the name of the program and one error bar for the whole session, however long the recording is.

## 1. Introduction

Ordinary webcams can follow a person's gaze on a computer screen well enough to repeat known findings from the laboratory [1, 2, 3]. They are cheap and work at home, so they are attractive for research on reading, shopping, learning and attention. A common result of such a study is a dwell time or dwell share: the person spent 70% of the time on the left side of the page.

How wrong can such a number be? Answering this needs a second, better eye tracker that watches the same person at the same moment. This study uses recordings of that kind.

### The basics

*This part is for readers who are new to eye tracking. Others can go on to "The question".*

**What an eye tracker does.** An eye tracker estimates the point on a screen that a person is looking at, many times a second. Each estimate is called a *gaze point*. Laboratories use infrared eye trackers. Such a device shines weak infrared light at the eyes, which people cannot see. A camera films the pupil and the reflection of that light on the eye, and the direction of the gaze is calculated from the two. A *webcam eye tracker* has no such light. It uses only the picture of an ordinary camera, and software works out the gaze from the position of the iris, the coloured ring around the pupil. This is harder, because the iris fills only a small part of the picture and moves very little when the person looks at another place on the screen.

**Calibration.** Every person's eyes, seat and camera are different, so the software first needs examples. The person looks at a few dots at known places on the screen, and the software learns what the eyes look like for each place. Afterwards it can estimate the places in between. If the person later sits differently, what it learned may no longer fit.

**Dwell time and dwell share.** *Dwell time* is the time the gaze spends in one area of the screen. The *dwell share* is that time as a part of the whole. If a person reads for 100 seconds and looks at the left half of the screen for 60 of them, the dwell share of the left half is 60%. Such numbers are used as a sign of what people paid attention to. If the webcam reports 68% for this person, its error is 8 *percentage points*. This paper calls them points for short.

**Two kinds of error.** Every tracker misses the true point by some distance. For a dwell share it matters whether the misses change from moment to moment or stay the same (Figure 1). Suppose that every gaze point has its own error, once too far to the left, once too far to the right. Then some points cross the middle of the screen in one direction and some in the other, and over many points this nearly evens out. Now suppose that all points lie too far to one side by the same distance. Then nothing evens out, and the share is wrong however long the recording is. The field calls the first kind *variable error* (poor precision) and the second *systematic error* (poor accuracy). This paper calls a systematic error that a person keeps through the session a *lasting shift*. Hornof and Halverson showed for an infrared eye tracker that systematic error differs from person to person, cannot be reduced by averaging, and can be reduced with the help of targets that people have to look at, such as a button they click [20]. Open questions are how large it is in a webcam's dwell share, how long it lasts and whether an error bar can cover it.

![A new error at every point and one shared error](../figures/method_two_errors.png)

*Figure 1. The same simulated gaze with two kinds of error of the same size: 2.6 cm (standard deviation, the usual measure of spread) on a screen 53 cm wide. The webcam's sideways shift differed this much between the people in our data. Blue bars: 95% of the shares in 4,000 simulated sessions.*

**How sure a number is.** An *error bar*, or *95% interval*, is a range that is given with a number to show how sure it is. A good 95% interval holds the true value in about 95 of 100 cases. If the range is too narrow, it misses the true value more often. Intervals stand in brackets here: "8.4 (5.5 to 11.7)" means that the best estimate is 8.4 and that values from 5.5 to 11.7 fit the data as well.

### The question

The usual measure of an eye tracker's quality is the distance between the estimated and the true gaze point [4]. It does not translate into an error of the share, for two reasons. An estimate that is 5 cm off, about a tenth of the width of a 24-inch screen, does no harm in the middle of a large area and a lot of harm near its border. And the same distance can leave a share almost right or make it wrong, depending on whether the error lasts, as Figure 1 shows. If part of the error stays the same for the whole session, more data only make a wrong number look certain.

So we ask how far off a dwell share from a webcam is, how much of the error lasts, whether the calibration can warn of the error, and whether dots at the end can repair it. Then we run two other kinds of tracker on the same videos, to see whether the lasting error is a fault of our program.

### What is known

Gaze errors are often given as an angle at the eye. Seen from 57 cm, an angle of 1° covers about 1 cm on the screen.

Studies of infrared eye trackers have shown that the size of an area and the accuracy of the tracker together decide how many gaze points land in the wrong area [5, 6, 7].

Several studies recorded webcam and infrared gaze at the same moments. Kaduk and colleagues found an accuracy of 1.4° for a commercial webcam system and correlations of about 80 to 90% between the gaze points of the two trackers [15]. (A correlation says how closely two series of numbers move together: 0 means not at all, 1 or 100% means in perfect step.) Slim and colleagues found WebGazer, a free program for webcam eye tracking in the browser, less accurate in detecting short, subtle effects [1]. Mathema and colleagues report high agreement between a webcam and an infrared tracker in 38 people, with dwell time among their measures [16]. Serrano-Carot and colleagues recorded reading with a commercial webcam system and an infrared eye tracker, with 42 and 24 people [21]. Over all samples the average sideways error was small (0.25° and 0.10°), and they concluded that noise can be reduced by averaging over more observations. In such an average the shifts of different people can cancel. We therefore look at each person separately.

Other studies had no second eye tracker running alongside. Pavan and colleagues asked, on three public datasets of pictures, whether a model's own uncertainty shows for which user a webcam is unreliable. They found a partial relation whose interval included zero [17]. Their measure was the gaze angle, not dwell time. Belopolsky and Perdreau tested their commercial webcam system on 505 people and found an average accuracy of 2.4 cm, which became 0.6 cm worse after a three-minute task with head movements [19]. They name a recording together with a laboratory eye tracker as an important next step.

The dataset used here has been analysed before for the distance between the estimated and the true gaze point. That distance grew between the first and the last dots of the session, for WebGazer [10, 18] and for a small neural network [18].

Programs have been compared on the same webcam recordings before. Zhang and colleagues recorded 20 people with a webcam and an infrared eye tracker while they looked at dots [25]. A neural network that reads the whole face was off by 2.3 to 3.1°, and a program that works from the pupil and a model of the eye by 3.8 to 12.1°, depending on the distance. Saxena and colleagues ran three neural networks on the same videos of 65 people at home [26]. All three told the left half of the screen from the right (94 to 98% correct) better than the top from the bottom (82 to 89%). These studies measured how well the gaze on shown targets was found. We ask what the choice of program does to a dwell share during reading and writing, and to the error that stays.

Two studies are closest to this one.

**Hawkins (2023)** wrote a program that turns a calibration log into an error distribution for gaze duration [8]. It creates random paths of gaze, adds to every gaze point an error drawn from the calibration near that place, and counts how often the point still falls in the area. This says what a tracker would report for a known gaze. Bayes' rule then turns it round and says which true gaze is likely, given the report. The method was tried on simulated calibration data, including data with a constant bias. The paper does not compare its error distributions with a second eye tracker.

**Kosel and colleagues (2026, preprint)** had 77 people look at the same graphs once with a commercial webcam system and once with an infrared tracker, in separate sessions [9]. Differences between people did not agree between the two systems. From the average gaze positions the authors estimated an offset of about 3.7° that differs from person to person. In a simulation, an offset of this size was enough to explain the disagreement, and noise was not. A correction without targets failed. They concluded that webcams are ready for questions about groups but not about single learners, and named a possible repair: show targets at known places and subtract the offset. Their study had no targets, "so this correction remains to be tested".

### What this study adds

Here both trackers ran at the same moments, so the error of a share can be measured directly for each person and each stretch of time. We found no earlier study that reports, for dwell time from a webcam,

- how the error changes with the length of the recording;
- whether error bars hold the value of a second eye tracker;
- whether the calibration tells which person's share will be far off;
- whether showing the calibration dots again at the end repairs the shares.

We also measure the error and the lasting shift with two other kinds of tracker on the same videos, where only the tracker differs.

## 2. Data

We used a public set of recordings and collected no new data.

**Eye of the Typer** [10] is a public dataset of 51 people, 27 on a laptop and 24 on a desktop PC with a 24-inch screen. A webcam recorded them at 640 x 480 while a Tobii Pro X3-120 infrared eye tracker measured their gaze 120 times a second. Each person clicked on nine dots at the start. They then worked on four questions: they looked through a page of search results, opened pages, and wrote an answer. At the end they watched the nine dots again. In our test group a median of 17 minutes lay between the two sets of dots (9 to 30).

**Split.** If the same people are used for choosing the settings and for judging the result, the result looks better than it is. So the people were divided. Fifteen people were used for all choices. Two of them were the first files opened, and 13 were drawn at random within computer type. The other 36 were analysed after the choices had been written down and saved in the project's version history.[^plan] Results marked † come from analyses that were added after the main results were known. The comparison with two other trackers (question 7 below) was also added then, but its rules were written down before any gaze point of these trackers had been calculated. Its results carry no †, except those calculated after its answers were known.

**Pieces and averages.** A *piece* is one person, one question and one phase (reading or writing) with at least 20 seconds in which both trackers have a gaze point on the screen. Reading for a question and writing its answer are two *tasks*, so there are eight tasks and at most eight pieces per person. Dwell shares are calculated for each piece. The pieces of a person are averaged first, and then the people, so that everybody counts the same.

**Intervals.** The 95% intervals show how much an average depends on who happened to take part. A computer draws 33 people from the 33 at random, where the same person can be drawn more than once, and calculates the average again. It does this 10,000 times (4,000 times for correlations and for the size of the lasting shift). The interval holds the middle 95% of these averages.

**People left out.** Of the 15, one had an eye tracker with an error of about 4 cm at the dots and one had no eye-tracker data during the tasks. Of the 36, three were left out before any webcam result was calculated: the eye tracker did not record during the tasks (P_33), every task was shorter than 20 seconds (P_55), or the eye tracker had an error of 7.9 cm at the last dots (P_61). The limit was 3 cm. This leaves 33 people, 17 on laptops and 16 on PCs, with 214 pieces.

**How good is the reference?** We treat the infrared eye tracker as the truth, so its own error has to be much smaller than the webcam's. The eye tracker's own error at the dots was 1.1 cm at the start and 1.2 cm at the end (medians). On the same dots at the end our program was off by 5.1 cm† (median), about four times as much. Only the neural network comes close to the eye tracker's own error (section 4.9). During the tasks our program's point was on average 5.5 cm (4.7 to 6.5) from the eye tracker's. The eye tracker is not the source of the lasting shift of our program. Its own sideways offset at the first dots was -0.1 cm (-0.2 to 0.04), differed little between people (standard deviation 0.4 cm, against 2.6 cm for our program's shift in the tasks) and showed no clear relation to our program's shift (correlation -0.09, -0.48 to 0.31).†

**Time.** Both devices note the time of every measurement. If their clocks disagree, the gaze of different moments is compared. The webcam's time stamps were too early compared with the eye tracker's, by 0.43 seconds on laptops and 0.08 seconds on PCs. This was measured on the first group and corrected with one value for each type of computer. The lag was nearly the same for everyone with the same type of computer, on the dots and in the tasks.

## 3. Method

### 3.1 From a webcam frame to a dwell share

Questions 1 to 6 below are about our own open program. It goes from a *frame*, a single picture of the webcam's video, to the error of a dwell share in six steps (Figure 2).

1. **Find the face.** MediaPipe, a free program from Google, finds 478 points on the face in every frame, among them the corners of the eyes, the lids and the irises [11].
2. **Reduce it to five numbers.** Most of these points say little about the gaze. Five numbers are taken from them: how far the iris sits across the eye, how far down it sits, how far the lids are open, and how far the head is turned sideways and up or down. The first three are measured in both eyes and averaged. They are given as a part of the eye's width, so that they hardly change when the person sits closer to the camera.
3. **Calibrate on nine dots.** The person clicks on nine dots at known places. People tend to look at what they click, so the frames from 0.8 to 0.2 seconds before each click show what the five numbers are when the gaze is on that dot. For each dot the median of these frames is used. Eight of the 33 people, all on PCs, have only eight dots: the last click, at the bottom right, was not saved.
4. **Learn the link.** A *ridge regression* [12] learns from these examples how the five numbers go together with a place on the screen. It gives each number a weight. The weighted numbers are added up, once for the place from left to right and once for the place from top to bottom. The word ridge stands for a rule that keeps the weights small. With only nine examples, large weights would follow chance details of the examples.
5. **Follow the gaze.** While the person works, each frame now gives one gaze point. In the tasks every third frame was used. The time of all gaze points in the left half, divided by the time of all gaze points, is the dwell share of the left half. All gaze points count; they are not first grouped into fixations, the short rests of the eye. The top half works in the same way.
6. **Compare.** The same share is calculated from the infrared eye tracker for the same moments. The difference is the error of the webcam.

![The six steps from a webcam frame to an error](../figures/method_steps.png)

*Figure 2. From a webcam frame to the error of a dwell share. The face is MediaPipe's generic face shape, not a person of the dataset. The gaze points and shares in steps 5 and 6 are simulated.*

The eye tracker is not used to fit the calibration, because a real user does not have one. It was used to correct the time stamps, to set the sizes of the error bars on the first group, and to decide which people and which moments count.

Which numbers to take from the face, and how strongly to hold the weights down, had been decided earlier on another dataset. MPIIFaceGaze [13] holds pictures of people at their laptops together with the point each of them looked at. On ten people of that dataset who were not used for any choice, the average distance from the true point was 5.7 cm (4.9 to 6.4) or 6.2° (5.5 to 7.0) with nine calibration points. Nothing was changed for this study. The program can also smooth the gaze over five frames. This was not used here.

### 3.2 Five kinds of error bar

A user of a webcam sees only the webcam's share. An error bar should tell this user how far off the share may be. There are several ways to build one, and they differ in what they assume about the error. All five below are meant to hold the true share 95% of the time. The first belongs to picture A of Figure 1, the last three to picture B.

1. **A new error at every point.** Each gaze point gets its own error, drawn from the misses of the person's calibration, and the share is calculated again. This is repeated many times, and the bar holds the middle 95% of the shares. This is the simplest form of the idea in [8]. It has none of the refinements of the published program and is not a test of it.
2. **One size.** The webcam's share plus or minus a fixed amount, the same for everybody. It assumes nothing about where the error comes from.
3. **Same calibration error.** A calibration on nine dots is never exact, and slightly different ones would have been just as plausible. The computer draws many such calibrations and calculates the share with each. The bar holds the middle 95% of these shares. How far the calibrations differ is set by the average miss of the 13 usable people of the first group. This bar knows where on the screen a person's gaze was, but nothing about the quality of that person's calibration.
4. **Personal.** The same, with the person's own miss. It is measured by leaving out one dot at a time, fitting the calibration on the others and seeing how far the prediction lands from the dot. A person whose dots are predicted badly gets a wider bar.
5. **Personal, scaled.** The personal bar, stretched or shrunk by one factor that is the same for everybody.

In bars 3 to 5 the drawn error is shared by all gaze points of a session. The fixed amount in bar 2 and the factors in bars 3 and 5 are those with the best interval score (explained below) on the same 13 people. They were not chosen to hold the truth in exactly 95% of the cases. Every bar was widened by one percentage point on each side, the rounding of a reported share, and cut at 0 and 100%.

A bar can always be made safe by making it very wide, and precise by making it very narrow. The *interval score* [14] weighs the two against each other: it is the width of the bar, plus a penalty of 40 times the distance by which the bar misses the truth, both in percentage points. Lower is better. A bar that is 20 points wide and holds the truth scores 20. If it misses the truth by 2 points, it scores 20 + 80 = 100.

### 3.3 Questions and main comparisons

Among many comparisons, some look good by chance alone. So one comparison was named in advance as the main one for each question, always on the left half of the screen.

| Question | Main comparison |
|---|---|
| 1. How far off is the webcam's share? | Difference from the eye tracker, without sign |
| 2. Is it better than a good guess? | Webcam's error minus the error of the average of the other people in the same task |
| 3. Does the calibration tell whose error will be large? | Score of the personal, scaled bar minus the score of the bar with the same calibration error for everybody |
| 4. Does a longer recording help? | Error for stretches of 10 to 320 seconds |
| 5. Is a group average safe? | Webcam's share minus the eye tracker's, with its sign |
| 6. Do dots at the end repair the shares? | Change of the error when the calibration uses both sets of dots |
| 7. Is the lasting error a fault of our program? | Error and lasting shift of two other trackers on the same videos (section 3.4) |

Question 2 is there because a measurement is of use only if it beats a guess made without it. The guess is the average share of the other people in the same task, measured by the infrared tracker. It is hard to beat, because it rests on infrared data that a webcam user would not have. The second guess is an equal split, 50% for each half.

### 3.4 Two other trackers on the same videos

The two other trackers get the same frames and the same nine dots, and the same code does all steps after the gaze points.

- **Eye pixels.** This tracker works like WebGazer [22], a widely used free program. It does not measure the iris. It shrinks the picture of each eye to 10 by 6 grey pixels, and the 120 grey values go into the ridge regression in place of our five numbers. We rebuilt this part in Python and checked it against WebGazer's own functions. This is not a test of WebGazer, which goes on learning from clicks and cursor movements while a person works.
- **Neural network.** A neural network is a program that has learned its task from a very large number of examples. UniGaze [23] was trained by its authors on pictures of faces, among them five collections in which the direction of the gaze is known. The recordings used here are in none of its training data. It reads the direction of the gaze from the picture of the whole face, after the face has been turned upright and brought to a standard distance [24]. We used it unchanged. A direction becomes a place only together with a starting point. So we follow the line of sight from the head to the plane of the webcam. The position of the head is calculated from six of MediaPipe's points. A ridge regression on the nine dots leads from there to the place on the screen. The other two trackers do not use the position of the head.

All three trackers use MediaPipe to find the face and the eyes. Two settings were chosen on the first group, by the distance from the dots at the end: how strongly the ridge holds the weights down, and for the network also whether the position of the head is used. Section 4.9 gives the result without it. Our program kept its setting, and the same rule would have chosen it again. Each tracker first had to show on the first group that it follows the gaze at all, and all three did: sideways, their gaze points and those of the eye tracker had average correlations of 0.90 to 0.97.

**How a lasting shift is measured.** Whether a gaze point counts as left or right is decided at the middle of the screen. So for each piece we take how far to one side the webcam's estimate lies when the eye tracker's gaze is at the middle, read from a straight line through the points of the piece. Only pieces in which the eye tracker's left share is between 5 and 95% count, because otherwise the gaze hardly crosses the middle. Some trackers show every movement smaller than it was, so the distance is converted to cm of true gaze. A shift of 1 cm changes a left share by about 3 points in these recordings. The size of the lasting shift is how much this distance differs between people (standard deviation), without the part that comes from changes between a person's own pieces.

By the rule set beforehand, a tracker has a lasting shift that matters if the whole 95% interval lies above 1 cm. An interval that holds 1 cm leaves the question open. A rank correlation, which compares the order of the people, then tells whether two trackers have the shift in the same people. They share it in part if the whole interval lies above 0, and have it mainly in different people if it lies below 0.5. These limits were also set beforehand.

## 4. Results

In sections 4.1 to 4.8 "the webcam" means the webcam read by our own program. All errors are in percentage points of the time. For a difference between two methods, an interval that contains zero means that the data do not show which one is better.

### 4.1 Off by 8 points left to right, by 21 points top to bottom

| Share of time in | Webcam's error | Guess: other people's average | Webcam minus guess |
|---|---|---|---|
| Left half | 8.4 (5.5 to 11.7) | 10.2 (8.4 to 12.5) | -1.8 (-5.6 to 2.0) |
| Top half | 21.4 (17.0 to 26.0) | 26.8 (23.6 to 30.4) | -5.4 (-10.7 to -0.1) |

*Errors in percentage points, with 95% intervals. In the last column, a number below zero means that the webcam was closer to the truth than the guess.*

From moment to moment the webcam followed the eye tracker closely across the screen (average correlation 0.90) and less closely down the screen (0.52).† The errors of the shares were very uneven. The median person's left error was 4.9 points. Four of the 33 people had an average error between 25 and 39 points, and the next one was at 16. In half of the pieces the left share was within 4.3 points, but in one piece out of ten it was off by more than 21 points.† Section 4.8 shows which results rest on the four people.

For the left half we could not show that the webcam beats the average of other people, neither overall nor in reading or writing alone. The few large errors weigh heavily here: for 24 of the 33 people the webcam was the closer of the two.† It clearly beats an equal split of the time, by 18.4 points (14.2 to 22.6). It also carries information about the person. Within each of the eight tasks, people with a larger left share on the eye tracker also tended to have a larger one on the webcam (rank correlations from 0.53 to 0.89).† For the top half the webcam was only just better than the average of other people, and in the first group it was not better at all (1.3 points worse, from 6.2 better to 9.6 worse).

Halves are the easiest case. Real studies use smaller areas, and there the errors grow:†

| The screen cut into | Error for the area a person looked at most | Time put into a wrong area |
|---|---|---|
| Two halves, left and right | 8.4 (5.5 to 11.7) | 8.4 (5.5 to 11.7) |
| Three columns | 14.1 (11.5 to 16.9) | 16.3 (13.6 to 19.3) |
| Four quarters | 19.1 (15.4 to 23.1) | 25.9 (21.4 to 30.5) |
| Nine fields, three by three | 18.1 (14.9 to 22.0) | 33.5 (29.5 to 37.9) |

*In percentage points of the time. The last column adds up the time that the webcam's shares would have to move between areas to match the eye tracker's.*

The distance between the estimated and the true point grew during the session, as others found with this dataset [10, 18]. It was 4.4 cm (3.9 to 5.0) for dots left out of the calibration at the start and 5.9 cm (5.0 to 6.9) for the dots at the end.† Measured against the eye tracker, the error during the dots at the end was 6.3 cm (5.4 to 7.2). The authors of the dataset report 12.2 cm for the program WebGazer in the same part of the session [10], about twice as much. The comparison is rough, because the people included, the correction of the time stamps and the way of averaging differ. It does not show that our five numbers are better than WebGazer's eye pixels: our own version of the eye pixels (section 3.4) missed the dots at the end by 5.4 cm (4.7 to 6.3), about as much as our program.

![Share of time by eye tracker and webcam](../figures/dwell_agreement.png)

*Figure 3. Share of time in the left half and the top half of the screen. The columns show reading and writing. Each point is one person in one task. On the line, both trackers agree. Above it the webcam's share is too large, below it too small.*

### 4.2 Recording for longer removes only part of the error

If every gaze point had its own error, the cure would be simple: record for longer. To test this, we calculated the shares from short and long stretches of the same recordings.

For the 23 people with at least 320 seconds of data, the error of the left share was 8.4 points after 10 seconds and 6.5 points after 320 seconds, a change of -1.9 points (-2.6 to -1.3†). It fell by about a quarter for 32 times as much data, and it was still falling slowly at the end. These 23 people did somewhat better than the whole group, because only one of the four with very large errors is among them. Over everybody the error was 9.8 points at 10 seconds (33 people) and 9.3 points at 160 seconds (31 people).

What stays is mostly a shift that a person keeps through the session. Three results support this.†

- *Taking the shift away.* For each piece we took the average shift between webcam and eye tracker in the person's other pieces and subtracted it. The error of the left share fell from 8.4 to 3.7 points (3.0 to 4.5). A webcam user cannot do this, since it needs the eye tracker. It shows how much of the error is a lasting shift. Most of it differs from person to person: with the average shift of the other people in place of the person's own, the error was 7.4 points (5.2 to 10.0).
- *Length without the shift.* With each person's average shift removed, the error fell from 5.5 points at 10 seconds to 2.5 at 320 seconds, by more than half (Figure 4). Here the shift was measured on the same data. In the 14 people with enough data to take it only from other parts of the session, the result was the same: 5.3 points at 10 seconds and 2.5 at 320.
- *Between and within people.* The sideways shift changes from piece to piece. Of this variation, 75% (57 to 82) came from differences between people and the rest from differences between pieces of the same person. The regression also pulls all estimates towards the centre, which looks like a shift but moves no point across the middle. The offset at the middle alone gave nearly the same number, 79% (61 to 87).

The shift is lasting but not constant. Within a person it varied over a range of 3.1 cm (median) between pieces. For the top half a similar part of the variation lies between people (70%, 33 to 84), but the shift is a smaller part of the problem: taking it away left an error of 16.0 points (13.2 to 19.0) out of 21.4.†

![Error by length of recording](../figures/dwell_length.png)

*Figure 4. Error of the left share by length of the recording, for the same 23 people. Blue: as measured. Orange†: after subtracting each person's average shift. Grey: what a new error at every point would give (the orange errors, handed out to random moments). Bands are 95% intervals.*

### 4.3 A new error at every point makes the bar far too narrow

A good 95% bar holds the eye tracker's value in about 95% of the pieces and is no wider than it has to be. The table shows both, and the interval score that combines them (lower is better).

| Left half | Bars that hold the truth | Average width | Interval score |
|---|---|---|---|
| A new error at every point | 30% (21 to 40) | 5 points | 267 |
| The same, centred on the webcam's share† | 41% (33 to 51) | 5 points | 254 |
| One size (26 points each way) | 91% (82 to 98) | 45 points | 87 |
| Same calibration error | 89% (81 to 96) | 40 points | 69 |
| Personal | 91% (84 to 97) | 36 points | 63 |
| Personal, scaled | 85% (77 to 92) | 28 points | 74 |

Bars built from a new error at every point missed the truth in 154 of 214 pieces. New errors added to estimates that already contain errors also move the share towards 50%, which puts the bar in the wrong place. So we also centred the same bars on the webcam's share, to judge only their width. They still missed 129.†

The other four bars held the truth far more often, in 85 to 91% of the cases, and they had to be wide to do so. Which of them is best cannot be told from these data: against the one-size bar, the score of the personal bar was lower by 24 (65 lower to 3 higher) and that of the personal, scaled bar by 13 (56 lower to 21 higher).

The misses are not spread evenly over people. Of the 18 misses of the one-size bar, 17 belong to the four people with very large errors, who have 23 pieces. For the other 29 people it missed 1 piece of 191.† So the 91% in the table is an average over two very different groups.

For the top half no bar was useful. The one-size bar held the truth in 98% of cases with an average width of 90 points out of 100. The personal bar scored 69 worse than the one-size bar (19 to 130) and the personal, scaled bar 29 worse (1 to 66), because both missed more often.

![Two kinds of error bar](../figures/dwell_error_bars.png)

*Figure 5. The same 214 pieces with two kinds of 95% error bar. Each horizontal line is the bar of one piece, and the black dot is the eye tracker's value. The bar is blue if it holds the dot and orange if it misses. The pieces are sorted by the eye tracker's value. Left: a new error at every point, centred on the webcam's share.† Right: personal, scaled, which missed most often of the other four.*

### 4.4 We could not show that the calibration tells whose error will be large

The calibration is the usual sign of quality that a webcam user has. If a person's dots are predicted badly, one would expect that person's shares to be wrong as well. Then the personal bars, which are wider for such people, should beat a bar that is built the same way for everybody.

The personal, scaled bar scored 5 worse than the bar with the same calibration error for everybody (from 25 better to 42 worse). Over people, the size of the predicted error and the actual error were only loosely related (rank correlation 0.31, -0.05 to 0.62). By the rule set in advance, a yes needed a better score and a clear relation. We found neither, although a moderate relation remains possible. The top half gave the same answer (17 worse, from 2 better to 43 worse; correlation 0.04, -0.34 to 0.41).

One simple sign did go with the error. People whose webcam left share lay far below that of the others in the same tasks had larger errors (rank correlation 0.67, 0.33 to 0.90).† It works here because the tasks lead nearly everybody to the left. Where people really differ in where they look, it would flag the wrong ones.

### 4.5 A group average is off as well

Many studies report only the average of a group. Errors of single people do little harm there if some are off to the left and others to the right.

Averaged over people, the webcam put 5.3 points less of the time in the left half than the eye tracker did (-9.3 to -1.7). The direction was the same in all eight tasks, by 2 to 7 points, but these are the same people each time. For the top half the difference was -3.4 points (-11.1 to 4.8). A good part of the left difference comes from the four people with very large errors. The median person's difference was -3.1 points, and without the four the average was -1.7 (-3.8 to 0.3).†

One likely reason is that the shifts of different people do not cancel completely. On average the webcam's estimate lay 1.5 cm (0.7 to 2.4) too far to the right.† Part of this is the regression's pull towards the centre. At the middle of the screen, the place that decides a left share, the offset was 1.0 cm (0.2 to 1.8) on average and 0.6 cm for the median person.† We do not know where the common part comes from.

### 4.6 Dots at the end bring no clear gain

If a shift lasts, dots with known places at the end of the session should reveal it, and the calibration could be corrected with them. In this dataset the nine dots were shown again after the work, so this can be tested.

Twenty-nine people had dots at both ends. With the calibration fitted on both sets, the error of the left share went from 8.6 to 7.8 points, a change of -0.8 (-2.3 to 0.7). For the top half the change was -2.1 points (-4.5 to 0.2). Subtracting the average shift seen at the end did not help either (left: 1.2, -2.2 to 4.8).

![Error with and without the dots at the end](../figures/dwell_repair.png)

*Figure 6. Error of the shares with the dots at the start only, and with both sets. Grey lines are people. Blue is their average with its 95% interval.*

Twenty of the 29 people gained, most of them a little, and one lost 13 points.† The shift seen on the dots at the end was only partly the shift during the tasks (correlation 0.45, 0.12 to 0.69, for the sideways offset at the middle of the screen, and 0.38, 0.00 to 0.69, for the average sideways shift).†

The second set of dots may be more useful for the error bar than for the share. With both sets, the personal, scaled bar scored 27 better than the one-size bar on the left half (8 to 55 better), and the predicted and the actual error of a person were related (rank correlation 0.64, 0.29 to 0.87†). This was not one of the main comparisons. The bar was compared only with the one-size bar, so it is open whether the person's dots or the places the person looked at made the difference. The misses on the dots alone were again only loosely related to the error (0.31, -0.12 to 0.66).†

The first group had looked more promising. In its twelve people with dots at both ends, the later dots lowered the left error from 9.1 to 6.3 points (change -2.8, -6.4 to 0.2).

*A correction.* The first run gave a change of 0.1 points (-2.0 to 2.7) in place of -0.8. In one person's file the log of the dots has a gap, and the code took frames of the next dot as well. This was found in a check after the run and corrected. No result outside this section changed.

### 4.7 Time off the screen

The analysis covers the moments in which the eye tracker found the gaze on the screen. During 13% of the webcam's time in the tasks (9 to 19) it did not, because the person looked away, for example at the keyboard, or because the eye tracker lost the eyes. The webcam still gave a gaze point, mostly in the lower half (76% of that time).† A user without an eye tracker cannot see this, and it can add to the errors above.

### 4.8 What rests on four people

Four of the 33 people had left errors of 25 to 39 points. In all four the webcam followed the gaze well from moment to moment (correlations from 0.83 to 0.94) but lay on average 4 to 9 cm to one side (3 to 9 cm at the middle of the screen, Figure 7). The table repeats the main results for the left half without them. They were picked by their result, so the last column is not an estimate for a new group. It shows what the averages rest on.†

| Left half | All 33 people | Without the four |
|---|---|---|
| Webcam's error | 8.4 (5.5 to 11.7) | 5.3 (4.0 to 6.7) |
| Error after taking away the shift of the person's other pieces | 3.7 (3.0 to 4.5) | 3.2 (2.6 to 3.8) |
| Part of the variation in the shift that lies between people | 75% (57 to 82) | 59% (36 to 75) |
| Webcam minus eye tracker, with its sign | -5.3 (-9.3 to -1.7) | -1.7 (-3.8 to 0.3) |
| Pieces missed by the one-size bar | 18 of 214 | 1 of 191 |

The lasting shift is there without them, in a weaker form. It then makes up about two fifths of the average error, and with them more than half. The error of the group average is no longer clear without them.

### 4.9 The same videos with two other trackers

| | Our program | Eye pixels | Neural network |
|---|---|---|---|
| Error of the left share (points) | 8.4 (5.5 to 11.7) | 9.6 (7.1 to 12.6) | 2.7 (2.0 to 3.6) |
| Difference from our program (points) | | 1.2 (-2.3 to 4.4) | -5.7 (-8.8 to -3.0) |
| Left error of the median person (points) | 4.9 | 6.3 | 2.1 |
| Left error after taking away the shift of the person's other pieces (points) | 3.7 (3.0 to 4.5) | 5.8 (4.7 to 7.1) | 1.7 (1.3 to 2.1) |
| Error of the top share (points) | 21.4 (17.0 to 26.0) | 22.3 (17.5 to 27.6) | 13.7 (8.5 to 20.1) |
| Lasting sideways shift (cm) | 2.7 (1.8 to 3.5) | 2.7 (1.8 to 3.4) | 0.9 (0.7 to 1.1) |
| Is it larger than 1 cm? | yes | yes | open |
| Left error at 320 seconds beyond what a new error at every point would leave (points) | 4.9 (2.8 to 7.7) | 5.8 (3.0 to 9.0) | 1.5 (0.8 to 2.3) |

*The same 33 people and 214 pieces for each tracker. The lasting shift needs at least two pieces per person that count (32 people), the last row at least 320 seconds (23 people).*

**The eye pixels have a lasting shift too, mainly in other people.** On average their left error did not clearly differ from that of our program, although ours was closer for 26 of the 33 people.† We could not show that the eye pixels beat the average of the other people (0.6 points better, from 3.8 better to 2.4 worse). Their lasting shift is clear. So the lasting shift is not a fault of our program alone. But it sits mainly in other people (Figure 7, left): the rank correlation between the shifts of the two trackers was 0.00 (-0.39 to 0.38). If each person had the same shift with both, it would be about 0.93. Of the four people with very large errors, two were off by only 3 and 6 points with the eye pixels, and the other two by 22 and 38.

**The neural network cut the left error to a third.** It was closer to the truth than our program for 28 of the 33 people.† The four people who were off by 25 to 39 points with our program were off by 1 to 7 points with the network. With the network one person was off by more than 10 points, with our program seven.† The network clearly beat the average of other people, by 7.4 points for the left half (5.5 to 9.9) and by 13.1 for the top half (8.2 to 17.6). With nine fields it put 18.7% of the time (14.1 to 24.6) into a wrong field, and our program 33.5%.† The average of the group was close for the left half (-0.9 points, -2.0 to 0.3), but the top half came out 8.2 points too high (2.1 to 15.7).

**About half of this gain comes from following the head.** With the direction of the gaze alone, the network's left error was 5.8 points (4.3 to 7.5). That is 2.6 less than with our program (from 5.7 less to 0.1 more) and 3.0 more than with the position of the head (1.7 to 4.5). What counts is that people move after the calibration: with the head held at its place during the nine dots, the error was 5.4 points (4.0 to 7.2). Up and down the position of the head changed little (14.7 in place of 13.7 points). Our program did not gain from it. With the position as three more numbers, its left error went from 8.4 to 8.1 points (change -0.3, -0.9 to 0.3). One likely reason is that people hardly move while they look at the nine dots, so a regression cannot learn from them what a movement does. The line of sight has this built in.†

**Whether the network has a lasting shift that matters stays open,** because the interval holds 1 cm. Part of its error does stay: the left error was 3.2 points at 10 seconds and 2.2 at 320, and the second number is 1.5 points more than a new error at every point would leave. People with a larger shift to the right with our program tended to have one with the network as well (rank correlation 0.41, 0.04 to 0.70). Both shifts are measured against the same eye tracker, so its own error can be part of this relation. Correcting the eye tracker by its offset at the first dots did not weaken it (0.48, 0.15 to 0.73). On the dots at the end, where no eye tracker is needed, it was not clear (0.34, -0.06 to 0.67).

![Shift of each person with our program and with the other trackers](../figures/dwell_other_trackers.png)

*Figure 7. Average sideways shift of each person at the middle of the screen, in cm of true gaze (section 3.4). Each point is one of the 32 people with enough data. Zero means no shift, above zero too far to the right. On the dashed line both trackers have the same shift. Left: the eye pixels have shifts of a similar size, mainly in other people. Right: with the network 25 of the 32 people lie within 1 cm of zero (12 with our program, 8 with the eye pixels).†*

**The eye tracker's own error.** At the dots at the end the network missed by 2.0 cm on average (1.7 to 2.4), and the infrared eye tracker itself missed the same dots by 1.5 cm (1.3 to 1.7; the 1.2 cm in section 2 is the median).† The network has an advantage here: it was calibrated on dots at the same places, and its settings were chosen by this distance on the first group. Part of the network's 2.7 points is the eye tracker's own error. With the eye tracker corrected by its sideways offset at the first dots, the network was off by 2.4 points (1.7 to 3.1).†

**A second tracker as a warning.** The difference between the shares of our program and the network went with the error of our program (rank correlation 0.72, 0.42 to 0.91; for the eye pixels 0.34, 0.00 to 0.63). But a left share far below that of the others is a warning already (section 4.4). With this taken into account, the relation was 0.43 (-0.005 to 0.76) for the network and 0.17 (-0.30 to 0.55) for the eye pixels, so we could not show that a second tracker adds to the warning.

The average of the gaze points of all three trackers was off by 4.1 points (2.8 to 5.8), more than the network alone. The eye pixels with WebGazer's own setting of the regression were off by 10.0 points (7.2 to 13.5).

## 5. Discussion

Kosel and colleagues concluded from separate sessions and a simulation that an offset of the person limits the webcam [9]. Our webcam and eye tracker ran at the same moments and show this offset directly. With our program its sideways part lasted through many minutes of work and made up more than half of the average error of a left share, or about two fifths without the four people with very large errors. The left share of the other 29 people was off by 5.3 points on average. Up and down, taking the shift away lowered the error only from 21.4 to 16.0 points.

The offset does not belong to the person alone. With the eye pixels it was mainly in other people. So a person who gives poor data with one program may give good data with another, and whom a study has to leave out depends on its program. Our program and the eye pixels learn all they know about a person from nine short looks at the dots. The network starts with what it learned from many other faces, and in our use it also takes into account where the head is. Following the head brought about half of its gain on the left share. So one source of the error is that people do not sit as they did during the nine dots.

On one point our result differs from that of Kosel and colleagues. In their data, differences between people did not agree between the two systems (correlations of at most 0.23). Here the order of the people within a task agreed fairly well (rank correlations from 0.53 to 0.89), as in the simultaneous recordings of Mathema and colleagues [16]. A correct order does not mean a correct share.

With our program group averages were off too, although much of this rests on four people. Kosel and colleagues found the same pattern in the group with the webcam as with the infrared tracker, but a much weaker one, and in their simulation offsets that differ between people were enough to produce this. An average shift to one side, as in our data, comes on top of that and moves the average of the group.

The dots at the end brought no clear gain, but they are not the repair that Kosel and colleagues suggest, which uses targets within the task or just before it. Ours came after the work, a median of 17 minutes after the first set, and people watched them in a different way than they read. Taking the lasting shift away with the eye tracker cut the error to 3.7 points, so there is room for a better repair. Targets during the task are the next thing to test. Mouse clicks could serve as such targets, because people tend to look at what they click. Hornof and Halverson used them in this way with an infrared eye tracker [20]. In our first group, however, the gaze just before a click lay on average 1.04 cm to its left, and the limit we had set in advance was 1 cm, so we did not try the repair. A study that does will have to allow for it.

**What this means in practice**

- *Choose the program with care, and name it.* On the same videos the left share was off by 8.4 points with our program and by 2.7 with UniGaze and the position of the head. Recording 32 times as long lowered the error of our program by 1.9 points. The network needs more computing: on a small graphics card (GTX 1650) it read about 25 pictures a second. It can run on the stored video after the session, as it did here.
- *Give one error for the session.* The number of gaze points says little about how certain a share is. With all three trackers more error was left after 320 seconds than a new error at every point would leave, so an interval that shrinks with the square root of the number of points is too narrow.
- *Expect wide bars with a simple tracker.* With our program, 26 points in each direction held the left share nearly always for 29 people and mostly failed for four, and we could not show that the calibration tells beforehand who they are. The left share of one person can then tell "nearly always left" from "half and half", and little more. For the network we did not test error bars.
- *Compare areas side by side.* For halves one above the other the error was 21.4 points with our program and 13.7 with the network, against 8.4 and 2.7 side by side. Three other neural networks also told left from right better than top from bottom [26].
- *Do not take a good calibration as proof of a good session.*
- *Report a simple guess next to it,* such as the average of other people in the same task, so that readers can see what the webcam adds.

**Limits.** Three programs were tested, all with nine calibration dots and all with the face found by MediaPipe. The error bars, the calibration as a warning and the dots at the end were tested with our program only. Commercial systems report an accuracy of 1.4° [15] and 2.4 cm [19]. Whether their errors last has to be measured for each of them. Four of the 33 people weigh heavily in the averages of our program (section 4.8), so the size of the average may differ clearly in a new group. The recordings come from one laboratory and from the screens and webcams of 2017. The tasks led people to look mostly left, so shares below 50% are rare for the left half. The eye tracker has an error of its own, at the known dots about a quarter of our program's and not much smaller than the network's (section 4.9). The main results are for halves of the screen; smaller areas have larger errors (section 4.1). Several explanations above come from analyses made after the main results were known. They are marked †.

## 6. Conclusion

Our program followed the gaze from side to side well and still got the dwell time wrong, because a sideways shift stayed through the session. The median person's left share was off by 4.9 points, and four of 33 people were off by 25 to 39. Recording for 320 seconds in place of 10 removed about a quarter of the error. The calibration gave no clear warning of a large error, and dots at the end gave no clear repair. A tracker that learns from eye pixels had a lasting shift as well, mainly in other people. UniGaze, a public neural network, combined with the position of the head, cut the error of the left share from 8.4 to 2.7 points on the same videos; whether it has a lasting shift that matters stayed open. A webcam's dwell time needs the name of the program and one error bar for the whole session, however long the recording is.

## Data and code

The dataset is available from its authors at [webgazer.cs.brown.edu/data](https://webgazer.cs.brown.edu/data/). The program, the plan with all changes, the code of the analysis and the results are at [github.com/saraundre/webcam-gaze-attention-tracker](https://github.com/saraundre/webcam-gaze-attention-tracker): `paper/STUDY_PLAN.md`, `video_study/`, `results/dwell_test.json` (planned), `results/dwell_extra.json` (marked † here), `results/click_check.json`, and for the other trackers `results/tracker_choices.json`, `results/trackers.json` and `results/trackers_extra.json` (marked †). The neural network is available from its authors at [github.com/ut-vision/UniGaze](https://github.com/ut-vision/UniGaze) for non-commercial use. No picture and no gaze data of any person are included.

An AI assistant (Claude, Anthropic) helped with the code, the analysis and the text. The author is responsible for the content.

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
20. Hornof, A. J., & Halverson, T. (2002). Cleaning up systematic error in eye-tracking data by using required fixation locations. *Behavior Research Methods, Instruments, & Computers, 34*(4), 592-604. [doi.org/10.3758/BF03195487](https://doi.org/10.3758/BF03195487)
21. Serrano-Carot, M., Angele, B., Xu, H., & Vasilev, M. R. (2026). Webcams can be used to study eye movements during reading. *Behavior Research Methods, 58*, 331. [doi.org/10.3758/s13428-026-03199-3](https://doi.org/10.3758/s13428-026-03199-3)
22. Papoutsaki, A., Sangkloy, P., Laskey, J., Daskalova, N., Huang, J., & Hays, J. (2016). WebGazer: Scalable webcam eye tracking using user interactions. *Proceedings of the Twenty-Fifth International Joint Conference on Artificial Intelligence*, 3839-3845. [ijcai.org/Proceedings/16/Papers/540.pdf](https://www.ijcai.org/Proceedings/16/Papers/540.pdf)
23. Qin, J., Zhang, X., & Sugano, Y. (2026). UniGaze: Towards universal gaze estimation via large-scale pre-training. *Proceedings of the IEEE/CVF Winter Conference on Applications of Computer Vision*, 5809-5820. [doi.org/10.1109/WACV61042.2026.00563](https://doi.org/10.1109/WACV61042.2026.00563)
24. Zhang, X., Sugano, Y., & Bulling, A. (2018). Revisiting data normalization for appearance-based gaze estimation. *Proceedings of the 2018 ACM Symposium on Eye Tracking Research & Applications*, 12:1-12:9. [doi.org/10.1145/3204493.3204548](https://doi.org/10.1145/3204493.3204548)
25. Zhang, X., Sugano, Y., & Bulling, A. (2019). Evaluation of appearance-based methods and implications for gaze-based applications. *Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems*, 1-13. [doi.org/10.1145/3290605.3300646](https://doi.org/10.1145/3290605.3300646)
26. Saxena, S., Fink, L. K., & Lange, E. B. (2024). Deep learning models for webcam eye tracking in online experiments. *Behavior Research Methods, 56*(4), 3487-3503. [doi.org/10.3758/s13428-023-02190-6](https://doi.org/10.3758/s13428-023-02190-6)

[^plan]: The plan was changed before the 36 people were analysed. After two people of the first group had been seen, questions 4 and 5 and two kinds of error bar were added; after three, question 6. After the results of the whole first group, four things were set: the rule for the size of the bars, the extra percentage point on each side, one time correction for each type of computer, and the main comparisons. For question 3 the main comparison became the bar with the same calibration error for everybody, in place of the one-size bar, because it is the stricter test of the calibration. A third planned way to use the dots at the end, subtracting the shift gradually over time, was not calculated. The analysis of the 36 people was run three times: first in full, then to add the degrees for two people whose distance from the screen was not recorded, and then after an error in the code was corrected (section 4.6). Later a question about mouse clicks was added and dropped after a check on the first group (section 5). It is question 7 in the plan, so question 7 of this paper is question 8 there. `paper/STUDY_PLAN.md` lists the changes and their reasons.
