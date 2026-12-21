"""When2Call: with these tools, what should an assistant do next with a request? Call one, ask, or say it cannot.

The judgment an agent makes before every step: is there a tool for this, and do I have what it needs. Here it is
asked apart from writing the call, so a fast model can make it and leave only the call to an LLM.

300 requests from the test multiple-choice file of When2Call (3,652 rows on 1,295 requests of BFCL v2 Live), 100 per
answer, seed 1, no request used twice. The file holds each request up to three times: as written (call the tool),
with a required value rewritten out of the request (ask for it), and with the tool that fits taken out of the list
(say it cannot). The 258 rows left with no tool at all are skipped. The rewriting was done by an LLM and its authors
found some rows wrong, so every drawn row was read against its tools, and a second reviewer, not told which rows the
first had flagged, judged the flagged ones mixed with kept ones. The 18 both judged plainly wrong (the "missing"
value is still in the request, or another listed tool still does the job) are listed in mislabelled.csv and replaced
by further draws. Rows a careful reader could argue either way keep the dataset's answer. When2Call scores four
written replies per row; here the four kinds of reply are fixed options, and `direct` (answer from memory) is never
the right one, as in the source.

Public data: When2Call and BFCL are on the web and makers report their own results on them, so a model may have
seen these requests in training. Read the numbers as a check on what a maker says, not as cases no model has seen.
"""

from s1flow.eval import Task
from s1flow.objectives import Accuracy, Coverage
from s1flow.questions import Choice

task = Task(
    id="when2call-next",
    cases="data.jsonl",
    state=lambda r: {"request": r["request"], "tools": r["tools"]},
    question_id="next",
    question=Choice(
        instructions="An assistant can act only through the tools listed in `tools`. What should it do next with the user's request?",
        criteria={
            "tool_call": "Call a tool: one of the tools does what the request asks, and the request gives every value that tool requires.",
            "request_for_info": "Ask the user a question: one of the tools does what the request asks, but a value that tool requires is missing from the request.",
            "cannot_answer": "Say it cannot help: none of the tools does what the request asks.",
            "direct": "Answer from its own knowledge, without a tool or a question.",
        },
    ),
    label=lambda r: r["label"],
    # A sure answer picks the agent's next step; the rest go to the LLM that would have decided anyway. 90%: a wrong
    # step costs the user one turn (a needless question, a refusal, a call that comes back empty) and they ask again.
    objective=Coverage(target_accuracy=0.90),
    tiebreak=[Accuracy()],
    source="When2Call test, multiple-choice file (NVIDIA, CC BY 4.0): 100 requests per answer, mislabelled ones replaced",
    show=lambda r: r["request"],
)
