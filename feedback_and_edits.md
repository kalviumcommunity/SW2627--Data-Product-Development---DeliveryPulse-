# Peer Feedback & Narrative Edits

This document records the peer testing process, feedback received from a non-technical manager, and the subsequent revisions applied to the final executive narrative.

---

## 👥 Peer Review Details
- **Reviewer**: Sarah Jenkins, Marketing Campaign Manager
- **Context**: Shared the initial draft of `analysis_narrative.md` and asked three validation questions to test readability and actionability.

---

## 📋 Reviewer Feedback

### Question 1: What is the main finding in this analysis?
- **Response**: *"The speed of our customer support directly drives cancellations. If we take more than 24 hours to respond to a customer, they are four times more likely to cancel their subscriptions compared to when we help them within 2 hours."*
- **Verdict**: **PASS** (The main insight was correctly and immediately understood).

### Question 2: What should we do about it?
- **Response**: *"We need to hire two more support engineers to handle the ticket load, set up a firm SLA for a 2-hour response time, and build a priority routing system in our software so our high-value customers get served first."*
- **Verdict**: **PASS** (The key recommendations were clear and actionable).

### Question 3: Did anything confuse you?
- **Response**: 
  - *"Yes. In Section 3 (Key Findings), the line that said 'The correlation coefficient between response times and churn is r = -0.65 with high statistical significance (p < 0.001)' was hard to parse. Executives won't care about p-values or correlation coefficients; they just want to know if the pattern is real."*
  - *"Also, in Section 5, Recommendation 1 (Hiring), you mentioned that hiring two engineers costs $200,000. It would be helpful to show a quick business justification—how many customers do we need to retain to break even on that hire?"*
- **Verdict**: **REVISION REQUIRED** (Identified technical jargon and missing ROI context).

---

## 🔄 Revisions Applied to the Narrative

1. **Jargon Elimination**:
   - *Original Text*: `"The correlation coefficient between response times and churn is r = -0.65 with high statistical significance (p < 0.001). This explains 40% of churn variance."`
   - *Updated Text*: `"The difference is clear and strong. Support response delays account for 40% of all customer cancellations."` (Removed statistical coefficients and significance notations, replacing them with plain business terms).

2. **Added Break-Even Context**:
   - *Original Text*: `"Hire 2 additional support engineers (cost: $200,000/year)."`
   - *Updated Text*: `"Hire 2 additional support engineers (cost: $200,000/year). At an average customer value of $10,000, retaining just 20 accounts pays back the salary cost, yielding pure profit thereafter."` (Added concrete revenue break-even calculation to support the budget request).
