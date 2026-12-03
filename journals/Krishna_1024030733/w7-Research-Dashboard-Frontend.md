# Week 7: Building the Research Dashboard Frontend

## Work Completed

During Week 7, the focus was on developing the frontend for the SAGE research dashboard. The existing workflows were translated into two interactive pages: a research page and a playground.

The research page visualizes the prompt-routing pipeline, covering feature extraction, prediction, and scoring. The playground allows users to submit prompts, test equivalent phrasings, and explore benchmark tasks.

The frontend integrates with the existing backend to display the selected model, estimated pass probabilities, token consumption, and routing time. It also distinguishes between low predicted success and close policy decisions. Live predictions and archived benchmark verdicts are presented separately to ensure clarity about the source of each result.

## Learning Outcomes

This week provided practical experience in frontend development and backend integration. It highlighted the importance of presenting model predictions and experimental results clearly. It also improved understanding of responsive design and testing interfaces with real data, particularly tables, long labels, and task controls on smaller screens.

**Project Evidence**

- [index.html](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/index.html)
- [playground.js](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/playground.js)
- [dashboard.css](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/dashboard.css)
