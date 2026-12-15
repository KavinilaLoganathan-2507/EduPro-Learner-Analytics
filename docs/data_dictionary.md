# EduPro Dataset Data Dictionary

Verified against `data/raw/EduPro_dataset.xlsx` (`Users`, `Teachers`, `Courses`, `Transactions`).

## 1. Users (3,000 rows × 5 columns)
| Column | Type | Description | Quality Notes |
| :--- | :--- | :--- | :--- |
| `UserID` | `str` | Primary key (`U00001`–`U03000`) | 3,000 unique, 0 nulls |
| `UserName` | `str` | Learner handle | 3,000 unique, 0 nulls |
| `Age` | `int` | Learner age in years (`15`–`35`) | 0 nulls, 0 IQR outliers |
| `Gender` | `str` | Learner gender (`Female`, `Male`) | 1,520 Female, 1,480 Male |
| `Email` | `str` | Contact email *(extra vs. brief)* | 3,000 unique, excluded from analytics |

## 2. Courses (60 rows × 8 columns)
| Column | Type | Description | Quality Notes |
| :--- | :--- | :--- | :--- |
| `CourseID` | `str` | Primary key (`CR00001`–`CR00060`) | 60 unique, 0 nulls |
| `CourseName` | `str` | Course title | 58 unique (`Deep Learning` & `NLP` appear twice across distinct `CourseID`s) |
| `CourseCategory` | `str` | Subject domain (12 categories, 5 courses each) | 0 nulls |
| `CourseType` | `str` | Pricing tier (`Free`, `Paid`) | 38 Free, 22 Paid |
| `CourseLevel` | `str` | Difficulty (`Beginner`, `Intermediate`, `Advanced`) | 21 Beginner, 18 Intermediate, 21 Advanced |
| `CoursePrice` | `float` | Listed price (`0` for Free; `0.78`–`490.90` for Paid) | 100% consistent with `CourseType` |
| `CourseDuration` | `float` | Course duration (`1.20`–`49.73` hours) | 60 unique, 0 nulls |
| `CourseRating` | `float` | Course rating (`1.13`–`4.94`) | 0 nulls |

## 3. Teachers (60 rows × 7 columns) *(Extra Sheet)*
| Column | Type | Description | Quality Notes |
| :--- | :--- | :--- | :--- |
| `TeacherID` | `str` | Primary key (`TC00001`–`TC00060`) | 60 unique, 0 nulls |
| `TeacherName` | `str` | Instructor full name | 60 unique |
| `Age` | `int` | Instructor age (`27`–`50`) | 0 nulls |
| `Gender` | `str` | Instructor gender (`Male`: 33, `Female`: 27) | 0 nulls |
| `Expertise` | `str` | Instructor primary subject (same 12 domains) | Matches `CourseCategory` in 41.11% of transactions |
| `YearsOfExperience` | `int` | Teaching experience (`1`–`24` yrs) | 0 nulls |
| `TeacherRating` | `float` | Instructor rating (`1.05`–`4.97`) | 0 nulls |

## 4. Transactions (10,000 rows × 7 columns)
| Column | Type | Description | Quality Notes |
| :--- | :--- | :--- | :--- |
| `TransactionID` | `str` | Primary key (`TT00001`–`TT010000`) | 10,000 unique, 0 nulls |
| `UserID` | `str` | Foreign key → `Users.UserID` | 0 orphan keys; all 3,000 users active |
| `CourseID` | `str` | Foreign key → `Courses.CourseID` | 0 orphan keys; all 60 courses active |
| `TransactionDate` | `datetime` | Enrollment date (`2025-01-01` to `2025-12-30`) | 100% valid Excel date serials |
| `Amount` | `float` | Transaction amount *(extra vs. brief)* | Matches `CoursePrice` in 10,000/10,000 rows |
| `PaymentMethod` | `str` | `PayPal`, `Credit Card`, `Bank Transfer` *(extra)* | 0 nulls |
| `TeacherID` | `str` | Foreign key → `Teachers.TeacherID` *(extra)* | 0 orphan keys; all 60 teachers active |
