# Deadline IQ: Data Design Sheet
## 1. Purpose
Creating a synthetic data set which mimics students and the tasks they have to complete before given deadline to train a model so that it can learn to predict whether a task will be missed. The data is simulated not real.

## 2. Key terms
- **Label**: The output model learns to predict, 1 = missed, 0 = on time.
- **Hidden Traits**: Something which helps mimic student behaviour in real life like procrastination to make data in the simulation a little realistic.
- **Snapshot**: The day we ask the model probability of missing a task before the due date or deadline by using current information provided by student like no. of days before due date,difficulty of task, estimated hours, etc. 
- **Noise**: Random data which makes outcome uncertain making model learn hidden patterns rather than rediscovering my formula and learning nothing real.
- **Data Leakage**: Model getting information in training it would never get in real life like final outcome or hidden traits such as procrastination.
   
## 3. Table 1: Students

| Column | Meaning | Hidden? |
| --- | --- | --- |
| Student_id | Unique no. for each person | No |
| Procrastination | How many hours does student delayed to complete or to even start the task and has trait score 0
(starts early) to 1(last minute) | **Yes** |
| free_hrs_per_day | How many hours per day a student has to study | No |

Plan: About 200 students. Procrastination is spread so most are in the middle and a few are in extreme. free_hrs_per_day roughly between 1 to 6.

## 4. Table 2: Tasks (Known in advance)

| Column | Meaning | Hidden? |
| --- | --- | --- |
| student_id | Whose task is it as unique id assigned to unique student | No |
| difficulty | Subject difficulty for a student, 1 to 5 | No |
| est_hrs | hours the task takes to be completed | No |
| grade_weight | How much the task counts towards marks (in assignments for example 0.1 = 10%) | No |
| due_date | deadline final or submission day or date | No |

plan: 3 or 4 tasks per student per week, over 8 to 12 weeks ( about 25 to 50 tasks per student).

## 5. Table 3: Features at the snapshot (what the model may see)

| Features | How it is computed | 
| --- | --- |
| snapshot_day | **This is the input used to compute features**. Any random day 1 to 10 days before the due date. |
| days_left | due_date minus snapshot_day |
| est_hrs | copied from table 2 |
| slack | days_left x free_hrs_per_day minus est_hr |
| deadlines_next_72h | Count of the student's other tasks due within 72 hrs after the snapshot |
| past_on_time_rate | Share of the student's earlier tasks (due before the snapshot) finished on time |
| num_past_tasks | no. of tasks past_on_time_rate is based on |
| difficulty | same table 2 |
| grade_weight | same table 2 |
| free_hrs_per_day | same table 1 |  

**student_id** is not a feature in table 3 because it is used as an identifier. **due_date** is used to sort tasks using time-based split.
Rule for first tasks with no history: use a default of 0.85(the average on time rate),
and num_past_tasks = 0

**What the model sees (Final Feature list):**
- days_left, 
- est_hrs,
- slack, 
- deadlines_next_72h,
- past_on_time_rate, 
- num_past_tasks, 
- difficulty,
- grade_weight, 
- free_hrs_per_day. 
- **The label is missed.**

## 6. Table 4: Outcome

| Column | Meaning | Keep it for training |
| --- | --- | --- |
| miss_probability | result of risk formula, 0 to 1 | **No, internal only** |
| missed | Random draw from miss_probability: 1 = missed, 0 = on time | Yes, this is a label |

## 7. Risk formula in plain words
Risk goes UP with:
- Higher procrastination.
- Cluster of deadlines within 72 hrs.
- High task difficulty.

Risk goes DOWN with:
- More slack.

Then to risk score(to make risk score realistic):
- Add noise.
- Squash sigmoid:get probability between 0 and 1 even though risk score can be any number.eg:-4:0.02.
- Tune the baseline constant(also known as bias or intercept).
- Realistic imbalance is 10 to 20 percent of task misses(actual no. will be written after coding).

## 8. Generation Order
1. Create Students.
2. Create each student's task and sort them by due date.
3. Go through each student's task by due date order. For each task:
   a. Pick a snapshot day.
   b. Compute the features of the task using data/info available before or on the snapshot day.(uses tasks whose due date is before snapshot day).
   c. Compute miss probability.
   d. Draw missed.
4. Save the file.

## 9. Columns to drop before training
- Procrastination (hidden trait).
- miss_probability (gives away the label).
- any raw risk scores, noise value, or actual hours worked.

## 10. Columns saved but not used as features for training
- student_id (for grouping).
- due_date (for the time-based split).
- snapshot_day (to re-calculate adn re-evaluate risk and priotiy scores).

## 11. Leakage questions
1. **Hidden Columns:** procrastination and miss_probability and any value created after the outcome for example raw risk scores, noise values, or actual hours worked.
2. **Order and defaults:** tasks must be generated in due-date order so earlier outcomes exist before they are used as history. Only tasks due before the snapshot count. First tasks use the default 0.85.
3. **deadlines_next_72h:** not data leakage, because due dates are known in advance. It would become leakage only if I used whether those other tasks which (but you may not use outcomes (missed or on time) of tasks that haven’t happened yet at the snapshot) were missed, or counted the task itself.

## 12. Sanity checks after generating
- [ ] missed rate is between 0.10 and 0.20.
- [ ] running the script twice gives an identical file (fixed random seed).
- [ ] missed tasks have lower average slack than on-time tasks.
- [ ] no hidden or internal columns in tasks.csv.
- [ ] no unexpected missing values.
- [ ] days_left spreads across 1 to 10.

## 13. Example row (made-up)
| student_id | days_left | est_hrs | slack | deadlines_next_72h | past_on_time_rate | num_past_tasks | difficulty | grade_weight | free_hrs_per_day | missed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 17 | 4 | 6 | 8 | 2 | 0.55 | 11 | 4 | 0.2 | 3.5 | 1 |

## 14. Formulas
1. slack = days_left x free_hrs_per_day - est_hrs.
2. 2. risk score = procrastination effect + deadline clustering effect + difficulty effect - slack effect + baseline + noise.
3. miss_probability or sigmoid = 1 / (1 + e^(-risk score)).
4. priority = risk x grade_weight / max(slack, 0.5).
5. slack_ratio = slack / est_hrs. (Slack scale: the risk formula uses slack_ratio = slack / est_hrs, capped between -1 and 3,
so no single factor dominates and big and small tasks are treated fairly.)

## 15. Notes in my own words (write after coding)
- What synthetic data is and why we use it:
- Why noise matters:
- Why the model must not see the hidden trait:
- What the snapshot is: