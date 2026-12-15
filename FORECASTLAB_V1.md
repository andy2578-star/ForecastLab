# ForecastLab v1 — experimental practice engine

Goal: improve on the single-model binary baseline, at zero authorized spend.

- Fixed Metaculus practice tournament only. GET requests to Metaculus; no forecast or comment submission code.
- Up to two open, unclosed binary questions per run; at most four OpenRouter free-router requests, no retries or paid fallback; zero reported cost required for every accepted response.
- Keyless GDELT news headline leads (up to six, dated within 30 days). Headlines are not verified full-text evidence. Failure falls back to explicitly evidence-limited forecasting.
- Two separate prompts: outside-view base-rate reasoning and inside-view causal reasoning. The router can choose the same underlying model, so independence is not assumed.
- Conservative arithmetic ensemble and uncertainty shrinkage; this is a heuristic, not empirically calibrated.
- Practice logs retain component probabilities, combined probability, timestamp, question identifier and news lead count. No credentials or raw model text.
- Brier score function for binary outcomes: (probability - outcome)^2, lower is better. Compare ensemble, both components, and a 0.5 baseline on the same prospectively recorded resolved questions.

## Evaluation gate

Run on the test area first. Confirm the request cap, valid probabilities and zero cost. A successful run is an integration test, not evidence of predictive skill.

For a prospective evaluation, retain one forecast per question before its close; score only when it resolves to yes/no, excluding annulled questions. Aim for at least 30 resolved forecasts over 30 days before drawing even preliminary conclusions. Report sample size, mean Brier score, coverage, and failures. Do not select only good results or use resolved outcomes as input.

Competition rollout requires confirming the specific tournament, scoring/coverage rules, legal terms and owner authorization for external submissions. No competition publishing is enabled by this version. The three original forecasting workflows remain paused. The practice workflow runs on an explicit change to the engine on main or manual dispatch; it has no recurring schedule. Do not add automatic paid API fallback.
