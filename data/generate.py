import numpy as np
import pandas as pd

SEED = 42   #starting no. of random sequence of no. already present in computer.Repeatability of those random no.s everytime we run the code.This makes the student behaviour like procrastination same every time we run that is each student has a fixed procratination score making it closer to real human behaviour.
N_STUDENTS = 200
N_WEEKS = 10

rng = np.random.default_rng(SEED) #random number generator

def make_students():
    student_id = np.arange(1, N_STUDENTS + 1) #student id from 1 to 200
    procrastination = rng.beta(2, 2, size=N_STUDENTS) #beta distribution to generate procrastination score for each student.beta coz many students ar ein middle for procrastination.
    free_hrs_per_day = np.round(rng.uniform(1, 6, size = N_STUDENTS),1)#np.round to round the no. of free hours to 1 decimal place. Uniform distribution to generate free hours per day for each student.

    students = pd.DataFrame({
        "student_id": student_id,
        "procrastination": procrastination,
        "free_hrs_per_day": free_hrs_per_day
    })
    return students

def make_tasks(students):
    pass

def add_features_and_labels(students,tasks):
    pass

def main():
    students = make_students()
    print(students.head())#prints first 5 rows of the students dataframe to check if the data is generated correctly.
    print(students.describe())#prints count, mean, min and max of each column to check if the data is generated correctly.
    print(students.isna().sum())#prints the no. of missing values in each column to check if the data is generated correctly.

if __name__ == "__main__":
    main()