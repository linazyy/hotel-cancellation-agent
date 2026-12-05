## Rules

### Always (building the agent and agent runs)
- Never modify the input data: anything in data/raw/, or the file a run is given.
- After every filter, merge or drop, print the number of rows and the reason.
- Every number in a report or write-up comes from a file in results/; name the script that made it.
- Fix random seeds, and log the prompt, output and model name of every model call.
- No causal claims unless the design supports them. Say "I am not sure" when you are not.

### Building and testing the agent only (not during /analyze-cancellations)
- Follow plan.md. Ask before changing anything in it, and list every analysis choice you make.
- Stop at every checkpoint in plan.md and wait for approval before the next step.
- data/README.md describes every column of data/raw/hotels.csv (meaning, units, coding). Read it before working with that data.

### During an /analyze-cancellations run
- Follow .claude/skills/analyze-cancellations/SKILL.md and docs/data-contract.md only.
- Do not read plan.md, mistakes.md, CHANGELOG.md, data/README.md or other runs' results: they describe the
  developer's hotel case, not this data.
- Ask no questions unless the run is interactive; write every choice to results/<run>/assumptions.md.
