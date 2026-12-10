---
name: repo-metrics
description: Record the three numbers worth checking every few weeks (lines of code, duplication percentage, cost per task) in docs/metrics.md. Use when asked for repo metrics or a periodic health snapshot. Example of a custom skill that ships its own script.
---

# Repo metrics

An example of a user skill that bundles a script.

1. Refresh the duplication report: `npx --yes jscpd@5.4.3 .`
2. Run the bundled script from the repository root, passing the cost per task if the user gave
   one (from `/usage` or billing; otherwise leave it out):

   ```bash
   python .claude/skills/example_user_skills/repo_metrics.py --cost-per-task 1.20 --tasks 8
   ```

3. The script appends a row to `docs/metrics.md`. Show the user the last three rows and point
   out trends: rising duplication means agents are rewriting instead of reusing; rising cost per
   task means context or churn problems.
4. If duplication has stayed well below the `.jscpd.json` threshold, suggest a human lowers it.
