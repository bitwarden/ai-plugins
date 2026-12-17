# Test Plan: PM-90001 Rename a folder from the vault sidebar

Stories with tests: PM-90001. Excluded: PM-90002: NOT READY.
Sources not checked: none.
Stated scope: none.
Layer not assigned: PM-90001: T-6.
Manual tests: PM-90001: T-1, T-2.

## Tests

| ID  | Story    | AC   | Source | What it checks                                        | Expected result                                  | Layer                                          | Method    | Kind          | Timing                                         |
| --- | -------- | ---- | ------ | ----------------------------------------------------- | ------------------------------------------------ | ---------------------------------------------- | --------- | ------------- | ---------------------------------------------- |
| T-1 | PM-90001 | AC-5 | AC     | The rename dialog matches the design                  | The rename dialog matches the design             | exploratory                                    | manual    | feature       | build once the feature is working              |
| T-2 | PM-90001 | AC-3 | AC     | A screen reader announces the new folder name on save | The screen reader announces the new folder name  | E2E                                            | manual    | accessibility | build once the feature is working              |
| T-3 | PM-90001 | AC-1 | AC     | Renaming a folder from the sidebar shows the new name | The sidebar shows the folder under its new name  | E2E                                            | automated | feature       | build once the feature is working              |
| T-4 | PM-90001 | AC-2 | AC     | An empty folder name is rejected                      | The rename is rejected                           | unit                                           | automated | feature       | build with the code                            |
| T-5 | PM-90001 | AC-1 | AC     | The server stores the new folder name after a rename  | The folder is returned with its new name         | integration                                    | automated | feature       | build once the feature is working              |
| T-6 | PM-90001 | AC-4 | AC     | Items in a renamed folder stay in that folder         | Every item that was in the folder is still in it | not assigned: layer recommendation unavailable | automated | feature       | not assigned: layer recommendation unavailable |

## Traceability

| Story    | AC   | Tests    | Unspecified items          |
| -------- | ---- | -------- | -------------------------- |
| PM-90001 | AC-1 | T-3, T-5 | none                       |
| PM-90001 | AC-2 | T-4      | Maximum folder name length |
| PM-90001 | AC-3 | T-2      | none                       |
| PM-90001 | AC-4 | T-6      | none                       |
| PM-90001 | AC-5 | T-1      | none                       |

## Unspecified (no test designed)

| Story    | AC   | Item                                     | Source                |
| -------- | ---- | ---------------------------------------- | --------------------- |
| PM-90001 | AC-2 | No maximum folder name length is defined | not defined in the AC |

## Excluded stories

| Key      | Reason                                          |
| -------- | ----------------------------------------------- |
| PM-90002 | NOT READY: the story has no acceptance criteria |
