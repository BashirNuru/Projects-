# Student Study Habits, AI Use and Exam Scores

**Does it matter how much students use AI, or what they use it for?**

A data science project by Bashir Omondi Nuru, using 5,000 simulated student records.

> The data is synthetic. This project demonstrates a method. It is not evidence about real students.

## Key findings

| Question | Answer in this dataset |
|---|---|
| What matters most? | Study time: about 5.4 more exam points per extra daily hour |
| Does AI use matter? | Purpose matters more than hours |
| How well can scores be predicted? | Average error of 3.8 points on 1,000 unseen students (R² 0.84) |
| Do complex models help? | No. A linear model beat tuned gradient boosting and a random forest |
| Can it flag students who need support? | Alerts found 91% of students scoring below 60, but about one alert in three was wrong |

![Score gap by purpose of AI use](figures/ai-purpose-gap.png)

![What explains exam scores](figures/what-explains-scores.png)

### What happens when marking becomes more generous?

In a simulation, adding 10 points to every score raises the share scoring 90 or more from 5% to 19% and cuts the share below 60 from 21% to 5%, although nobody has learned more.

![Effect of generous marking](figures/generous-marking.png)

## Methods

- Data quality audit, including whether blank values are related to scores
- Welch ANOVA, Holm-corrected pairwise tests and effect sizes
- Regression with robust standard errors, interaction and curvature tests, and sensitivity checks
- Six models compared by repeated and nested cross-validation, with one final test
- 90% prediction ranges, error checks by student group and an early-support alert

## Run it

```bash
git clone https://github.com/BashirNuru/Projects-.git
cd "Projects-/AI AND EDUCATION/student-habits-ai-and-exam-scores"
pip install -r requirements.txt
jupyter notebook student-habits-ai-and-exam-scores.ipynb
```

To read it without installing anything, open the `.html` file in a browser.

![Support alerts](figures/support-alerts.png)

## Main limitations

Simulated data, associations and not causes, one AI purpose per student, and no information on subject, school or background. It should not be used to make decisions about real students.

## Credits

- Data: *Student Study Habits & AI Impact on Grades*, Kaggle (publisher: engammaratef)
- Structure adapted from [Student Habits AI Use and Exam Scores](https://www.kaggle.com/code/devraai/student-habits-ai-use-and-exam-scores), Kaggle, Apache 2.0
- The dataset is subject to the terms of its original source

## Author

Bashir Omondi Nuru · [GitHub](https://github.com/BashirNuru)
