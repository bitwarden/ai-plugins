# Requirements and ownership

## Know the requirements first, in both directions

Before writing, list every acceptance criterion and every note in the design or specification, and every place an element appears across the whole design. Each one ends as a test or as a decision you state. Where the change has acceptance criteria or a design, map each behavior a user will see back to a requirement; one with none behind it needs the agreement of whoever owns the requirements. Raise any two parts of the design that disagree before building. When the design conflicts with an earlier decision or with your own judgment, build what it shows and list your concerns for its owners: Design for look and layout, Product for behavior.

## Make each change one concern

Before writing, split out supporting work the feature needs, such as storage accessors, a refactor, a rename or a shared helper, into its own change that lands first. If describing the change needs the word "also", it is two changes.

## Keep a feature's code in the files of the team that owns it

When the feature only needs to appear in another team's file, add one call or one element there that hands off to your own code, and test the feature in your own tests. Several of that team's calls in a set order are not one call: ask the owner for a method. When the right change is to another team's code itself, do not route around it with a copy or a one-off wrapper: make the change agreed with that team, or stop and raise it if nothing was agreed.

## Use the owner's whole gate

Before you show, count, link to or suggest another feature, find the check its owner uses to decide whether a user can use it, and apply every condition in it, such as feature flags, settings, permissions and platform. Prefer calling the owner's check over copying it.

## Check whether a feature applies before doing any work for it

When you add code to a path that runs for every user or every request, check the cheapest condition first, such as a feature flag or the user's eligibility. When the feature does not apply, fetch, subscribe to and compute nothing, including in field initializers and constructors.
