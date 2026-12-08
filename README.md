# Ramp AI Index, weekly totals by model maker

`ramp_weekly.json` holds the weekly token spend and token volume that the
[Ramp AI Index](https://ramp.com/data/ai-index) publishes, summed per model maker
(Anthropic, OpenAI, Google, xAI, other). A GitHub Action rebuilds it each day from
Ramp's public chart data and commits it when Ramp publishes a change.

Values are on Ramp's own scale (an index, not dollars). Weeks run Monday to Sunday;
`week_start[i]`, `week_end[i]`, `spend[maker][i]` and `volume[maker][i]` line up.

Data: Ramp AI Index, Ramp Economics Lab. Ramp revises history when businesses
connect new providers, so earlier weeks can change.
