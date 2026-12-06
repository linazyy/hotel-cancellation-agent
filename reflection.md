# Individual AI Project – Reflection

## What I did and why

What interested me about AI agents, compared to conventional chatbots, was their ability to automate a workflow and be reused by non-technical users. I therefore started by identifying a potential user and a business problem: “Which customer and booking characteristics are linked to the highest cancellation rates, and what should a revenue manager do about them?” Using Claude Code, I built an agent that allows hotel revenue managers to obtain a detailed analytical report within minutes without writing a single line of code. Knowing that AI can make mistakes, I chose an analyst–critic architecture, assigning calculations to deterministic Python tools and giving the critic a fixed brief and a separate context to make its review as independent as possible.

## How I checked it

I conducted several smoke tests, manually verified cancellation rates through Excel pivot tables and compared results against an independent Python script. I personally evaluated 30 critic points and ran an additional audit in a separate session. Each round of testing helped me identify mistakes and progressively improve the agent from v1 to v4. To evaluate its added value and reusability, I compared a bare-prompt baseline (v0) with v4 on the original dataset and four altered versions containing different traps, all of which my final agent successfully handled.

## What went wrong and why

I recorded 43 mistakes, 12 of which I identified myself. During development, Claude sometimes made decisions without consulting me or introduced inappropriate methodological choices, such as a causal diagram for a descriptive analysis. I realised that giving instructions was not enough; I also needed mechanisms to verify that they were followed.

What surprised me most was that even when the numbers were correct, the report could still be misleading. In v3, 21 out of 23 adjusted regression checks failed to converge. Although this was visible in the individual results, none of the critics questioned whether the method had achieved its purpose. In v4, I addressed the convergence problem and required the report to explicitly state how many models converged.

## Connecting the dots

Looking across these mistakes, I noticed that the critics were better at checking what was written than recognising what was missing. All 30 critic points I evaluated were at least partly valid, yet important issues went undetected. Some interpretation errors even reappeared after I introduced additional instructions. This made me realise that a fresh context does not necessarily guarantee independent reasoning. I suspect this is more likely when both agents use the same underlying model, although I did not test a critic on a different model.

Interestingly, the baseline sometimes produced insights comparable to my final agent's and even provided a better explanation of data leakage in one case. The main advantage of my design was therefore not necessarily the quality of its insights, but its discipline in applying analytical rules, protecting personal information and maintaining an audit trail.

## What this implies for next time

If I were to build another agent, I would design the verification process alongside the agent itself, rather than discovering its weaknesses progressively. I would feel comfortable delegating repetitive calculations and initial report generation, but I would remain involved in methodological choices and the interpretation of evidence. Looking back, I was applying the scientific approach learned in class to the agent itself: formulating expectations, testing them, identifying failures and updating my approach.

My biggest takeaway is that automation does not reduce the importance of critical thinking; instead, it shifts the focus towards asking the right questions, challenging results and making well-founded business decisions.
