# Hephaestus work log

Record each qualifying event once from the project you are working in. Use the subcommands below only when their criteria apply. These commands do not require a specific response format.

- `decision` records a technical or implementation choice and the reasoning behind it.
- `finding` records a fact you verified that could help future work. Include a file path or command and what you observed. Exclude speculation.
- `lesson` records a problem after you have confirmed its cause and verified the fix. Describe how to apply the fix if the problem recurs.
- `failure` records a blocker or unexpected result, even when the cause or fix is unknown. Include the conditions and direct evidence. Skip trivial typos and repeat occurrences under identical conditions.
- `proposal` records a concrete improvement that has not been adopted. Explain the current problem and expected benefit. For improvements outside the requested scope, record the proposal without implementing it.

```sh
hephaestus decision '<choice>' --reason '<rationale and evidence>'
hephaestus finding '<verified fact>' --evidence '<file or command and observation>'
hephaestus lesson '<problem>' --cause '<confirmed cause>' --solution '<verified fix>'
hephaestus failure '<failure>' --context '<attempt and conditions>' --evidence '<error or observation>'
hephaestus proposal '<proposed change>' --context '<current situation and problem>' --reason '<rationale and expected benefit>'
```
