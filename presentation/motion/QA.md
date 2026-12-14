# Motion scenario QA

The normal renderer still verifies the pinned release workbook before rendering.
Use `--qa-scenario-data /path/to/scenario.json` only for an isolated draft. It changes only the +3/-3 series in scene 4 and records the input SHA-256 in the output manifest. It does not recalculate formulas or bypass the release workbook check.

The JSON object uses schema_version 1, scenario "aov_plus_3_materials_minus_3_p", periods 13 through 24 in order, twelve numeric balance values in EUR, payback as the first nonnegative period, and rates as [AOV change, material cost change] expressed as fractions. Supply balances and rates from the same recalculated scenario. Use a fresh output directory outside both repositories. Do not publish a QA render.

Run the offline regression from the repository root:

```bash
python3 -B tests/motion/test_scenario_qa.py
```

This regression compares SVG frames and does not need Office, network access or FFmpeg. MP4 rendering still requires FFmpeg and ffprobe.
