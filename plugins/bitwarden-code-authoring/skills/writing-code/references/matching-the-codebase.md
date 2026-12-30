# Matching the codebase

## Read before writing, and copy behavior as well as style

Read the file you are changing and its neighbors first, then match them: naming, ordering (an alphabetical list stays alphabetical), spacing, and how much is commented. When you add a dependency, check the order and spacing of every list you add it to. Before adding another of something the codebase already has, such as a prompt or a caller of an API, copy every check, convention and workaround the existing ones share.

## Reuse what the repository has

Use its existing libraries, helpers and patterns before writing a new one, such as its feature flag service, its calendar library for date arithmetic (tested across a daylight saving change and in more than one time zone) and its vetted cryptography library. Before using a dependency the repository does not already use, get AppSec's approval, even when another Bitwarden project uses it.

## State each fact once

Do not hardcode a value another system determines, store a value that can be derived, or type the same literal in two files that must agree. Logic written in two places goes into one shared function. Model states that exclude each other as one type with a case for each, not as optional fields that can contradict each other.

## Name for the logic, and give a new concern its own home

Name a constant for the rule it serves, not for its value. Call a thing by the term the code and docs already use for it. Put a new concern in its own class or service instead of growing an existing one, and split a method that does one of two distinct things depending on a condition into one method for each, so the caller chooses.

## Touch only what the change needs

Do not reformat, rename or refactor code around it.

## Add nothing the change does not use

No parameter that every caller sets the same way, no type or option that nothing reads yet, and nothing public that could stay private.
