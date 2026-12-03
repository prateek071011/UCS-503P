# Week 7: Building the Research Dashboard Frontend

## Work Completed

During Week 7, the focus was on developing the frontend for the SAGE research dashboard, translating the existing workflows into two interactive pages: the research page and the playground.

The research page visualizes the complete prompt-routing pipeline, including feature extraction, prediction, and scoring. The playground allows users to submit prompts, test equivalent phrasings, and explore benchmark tasks.

The playground integrates with the existing backend to display the selected model, estimated pass probabilities, token estimates, and actual routing time. It also distinguishes between low predicted success and close policy decisions. Additionally, live predictions are displayed separately from archived benchmark verdicts to maintain clarity about the source of each result.

## Learning Outcomes

This week provided practical experience in frontend development and backend integration. It highlighted the importance of presenting experimental results transparently so users can understand where each metric originates. It also reinforced the need for responsive design and testing layouts with real data, particularly tables, long labels, and task controls on smaller screens.

**Project Evidence** · [index.html](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/index.html) · [playground.js](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/playground.js) · [dashboard.css](https://github.com/prateek071011/UCS-503P/blob/main/code/sage/frontend/dashboard.css)
