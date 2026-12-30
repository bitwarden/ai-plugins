# Code authoring habits

Apply these while writing code, not as a check afterward. Where the repository's own `CLAUDE.md`, rules or skills differ, they win.

Before writing or changing code, tests or code comments, and before answering a review comment with a code change, invoke the `bitwarden-code-authoring:writing-code` skill and read the detail for each habit the change touches.

- **Read before writing, and copy behavior as well as style.** Match the file you change and its neighbors, and copy every check that similar code already shares.
- **Write no comment that restates the code.** Comment only what a reader cannot get from the code.
- **Check every claim against the code.** Read the code a comment, test name or description talks about before saying what it does.
- **Know the requirements first, in both directions.** Each requirement ends as a test or a stated decision, and each behavior a user sees traces back to one.
- **Make each change one concern.** Supporting work lands first, in its own change.
- **Prove each test can fail.** Break the code the way a plausible mistake would, and see the test fail.
- **Before deleting a test or an assertion, find out what it alone guards.**
- **Keep test names and doubles honest.** A name says what the test sets up and checks; a double produces only what the real system can.
- **Reuse what the repository has.** Its libraries, helpers and patterns come before a new one.
- **State each fact once.** No value another system determines, no stored value that can be derived, no logic written twice.
- **Name for the logic, and give a new concern its own home.**
- **Keep a feature's code in the files of the team that owns it.** Another team's file gets one call or one element.
- **Use the owner's whole gate.** Apply every condition the owner checks before showing, counting or linking another feature.
- **Check whether a feature applies before doing any work for it.**
- **Write for the users and the moments the change is not for.** A flag that is off, an empty list, an organization's item, a pending call, data that changes on screen, translated text.
- **Run it once the way a user would.**
- **Touch only what the change needs.**
- **Add nothing the change does not use.**
- **Fix the kind of mistake, everywhere it lives.** Including your other open changes.
- **Treat every later commit as new code.** A review fix, a merge and a rebase each get these habits again.
