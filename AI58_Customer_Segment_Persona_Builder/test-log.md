# Test log

Record the date, input, expected result, actual result and PASS/FAIL after running each test.

| ID | Test | Expected result | Status |
|---|---|---|---|
| T01 | Valid sample CSV | Data validates | NOT RUN |
| T02 | Missing required column | Clear validation error | NOT RUN |
| T03 | Empty CSV | Clear validation error | NOT RUN |
| T04 | Invalid date | Clear validation error | NOT RUN |
| T05 | Negative spend | Clear validation error | NOT RUN |
| T06 | Negative order count | Clear validation error | NOT RUN |
| T07 | Zero-order customers | Frequency score 1; segment assigned | NOT RUN |
| T08 | Recent purchase | Recency score 5 for <=30 days | NOT RUN |
| T09 | Old purchase | Recency score 1 for >180 days | NOT RUN |
| T10 | Segment summary | Four fixed segment rows | NOT RUN |
| T11 | AI response | Exactly two offers | NOT RUN |
| T12 | SMS length | At most 160 characters | NOT RUN |
| T13 | Missing Groq key | Helpful configuration error | NOT RUN |
| T14 | Privacy review | Prompt contains aggregates only | NOT RUN |

Do not change NOT RUN to PASS until the test has actually been executed.
