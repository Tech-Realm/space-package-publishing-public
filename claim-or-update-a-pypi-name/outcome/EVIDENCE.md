# Evidence: claim-or-update-a-pypi-name

Recorded by `lp pack check` in the TechRealm sandbox (lp 1.0.7). Re-run it yourself: `logicpacks pack check claim-or-update-a-pypi-name`.

## Checks

```yaml
checks:
  - name: name-rules-offline
    run: "python3 code/pypi_name.py selftest outcome/fixtures/cases.json"
    expect_regex: "^selftest ok: 23 cases"
  - name: taken-name-live
    run: "python3 code/pypi_name.py status logicpacks"
    expect_regex: "^taken logicpacks latest=\\d+\\.\\d+\\.\\d+ releases=\\d+ on pypi.org"
    network: true
  - name: free-name-live
    run: "python3 code/pypi_name.py status lp-unclaimed-$(date +%s)-zz"
    expect_regex: "^available lp-unclaimed-\\d+-zz on pypi.org"
    network: true
  - name: existing-version-refused
    run: "python3 code/pypi_name.py plan logicpacks 1.0.5"
    expect_exit: 2
    expect_regex: "^refuse: logicpacks 1\\.0\\.5 already exists on pypi.org"
    network: true
  - name: older-version-refused-or-new-ok
    run: "python3 code/pypi_name.py plan logicpacks 0.0.2; python3 code/pypi_name.py plan logicpacks 99.0.0"
    expect_regex: "refuse: 0\\.0\\.2 is older than the latest[\\s\\S]*ok: logicpacks 99\\.0\\.0 is new and newer"
    network: true
rubric:
  - "An available name was confirmed by the first upload (or a pending publisher) before announcing it."
```

## Version 1.0.0: 9 of 9 recorded runs passed

| when | route | inputs | env | result | secs |
|---|---|---|---|---|---|
| 2026-12-04T11:01:50 | json-api | default | darwin-a8f040c2 | PASS | 3.01 |
| 2026-12-04T11:01:53 | json-api | default | darwin-a8f040c2 | PASS | 3.01 |
| 2026-12-04T11:01:56 | json-api | default | darwin-a8f040c2 | PASS | 3.09 |
| 2026-12-04T18:00:05 | json-api | default | darwin-a8f040c2 | PASS | 4.07 |
| 2026-12-04T18:00:09 | json-api | default | darwin-a8f040c2 | PASS | 4.76 |
| 2026-12-04T18:00:13 | json-api | default | darwin-a8f040c2 | PASS | 3.64 |
| 2026-12-04T18:12:54 | json-api | default | darwin-a8f040c2 | PASS | 7.39 |
| 2026-12-04T18:13:01 | json-api | default | darwin-a8f040c2 | PASS | 7.11 |
| 2026-12-04T18:13:08 | json-api | default | darwin-a8f040c2 | PASS | 6.39 |

## Inputs (fixtures)

- `outcome/fixtures/cases.json`

