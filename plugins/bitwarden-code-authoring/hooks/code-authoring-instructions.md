# Code authoring habits

Apply these while writing code, not as a check afterward. Where the repository's own `CLAUDE.md`, rules or skills differ, they win.

- **Read before writing.** Read the file you are changing and its neighbors first, then match them: naming, ordering (an alphabetical list stays alphabetical), spacing, and how much is commented.
- **Write no comment that restates the code.** Comment only what a reader cannot get from the code: a constraint, an ordering requirement, a non-obvious reason. A comment describes the thing it is on, never its callers or the change that added it. When a change alters what code does, correct or delete every comment that described the old behavior, doc comments included, in the same change. Where the repository requires doc comments, keep them to one or two plain sentences.
- **Know the requirements first.** Before writing, list every acceptance criterion and every note in the design or specification. Each one ends as a test or as a decision you state.
- **Prove each test can fail.** As you write a test, break the code it guards, see the test fail, and restore the code. Test one behavior per test, and give each branch its own test, including the case where nothing should happen. Assert everything the behavior under test produces, not a fragment of it, and check that the test reaches the state its name claims.
- **Reuse what the repository has.** Use its existing libraries, helpers and patterns before writing a new one, such as its feature flag service, its calendar library for date arithmetic and its vetted cryptography library.
- **State each fact once.** Do not hardcode a value another system determines, store a value that can be derived, or type the same literal in two files that must agree.
- **Put a feature's code in the files of the team that owns the feature.** When the feature has to appear in a file another team owns, add one call or one element there that hands off to your own code. Test the feature in your own tests, not in theirs.
- **Check whether a feature applies before doing any work for it.** When you add code to a path that runs for every user or every request, check the cheapest condition first, such as a feature flag or the user's eligibility. When the feature does not apply, fetch, subscribe to and compute nothing.
- **Touch only what the change needs.** Do not reformat, rename or refactor code around it.
- **Add nothing the change does not use.** No parameter that every caller sets the same way, no type or option that nothing reads yet, and nothing public that could stay private.
- **Fix the kind of mistake, not the one instance.** When you or a reviewer find a defect, look for the same defect everywhere else in the change before moving on.
- **Read your whole diff before calling the work done.** Remove unused code, stale comments and leftovers.
