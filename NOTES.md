# What I checked, and what the agent got wrong

## What the agent got wrong
- I told the agent it had already read the repo. It had not: its first read was cancelled. It
  re-read every file before changing anything, but I should not have taken "you already read it"
  on trust either.
- The agent first modernized the helpers more than it had promised. It had told me it would fix
  only the wrong miles factor, but its first rewrite also changed `format_percent` (truncate to
  round) and `load_settings` (split on the first `=` only). I noticed, because I compared the
  rewrite against the list of findings it had given me, and the agent put both back to the old
  behaviour. They are still listed as open findings for me to decide on.
- A PowerShell replace wrote a literal `\n` into `config_loader.py`. It was caught when the
  patch output was read, and fixed before running anything.
- The agent's risk score is not "early". On the history file it catches 16 of 26 breakdowns in
  its top 30 cars, and the 80 percent rule catches 17 of 26. I would not have believed a score
  that claimed to beat the rule unless the numbers said so, so the numbers are printed.

## What I checked before I accepted its work
- Ran `pytest`: three tests failed at the start (the floor division in `wear_percent`, the
  missing reading treated as 0 km, and the due count that followed from the first). After the
  fixes, all four tests pass, including the new missing-reading test.
- Ran `python verify.py`: the interval is 15000 and the threshold is 80, in the code and in
  `settings.cfg`. Neither file's rule values were edited. The wear for 14,900 km reads 99.3
  percent, the average for two cars reads 59.67, and 100 km reads 62.1 miles.
- Also ran `print_report` on `fleet_sample.json`, which includes the car with no reading, to see
  that the nightly report really runs end to end and does not crash.

## What the data actually said
- Total mileage (`odometer_km`) and age (`age_years`) do not separate the cars that broke down
  from the ones that did not. The group averages are almost identical (mileage about 53,300 vs
  53,400 km, age about 5.9 years in both), so the obvious "old, high-mileage cars break down"
  answer is not in the data.
- What does separate them: km since the last service (7,261 vs 11,678 km on average, the biggest
  gap), then average daily km (131 vs 160) and load factor (0.51 vs 0.60). Those are the three
  columns I trusted for the risk score, because the gap is large and a random broken car ranks
  higher than a random fine one far more often than chance.
- Caution: only 26 of the 120 cars broke down, and the score catches different cars than the
  80 percent rule rather than clearly more. It is a ranking aid, not a prediction model.
