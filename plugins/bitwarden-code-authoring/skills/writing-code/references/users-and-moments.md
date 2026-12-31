# Users and moments

## Write for the users and the moments the change is not for

Work out what the change does with the feature flag off, for a user without the feature, with an empty or filtered list, with an item an organization owns, with another dialog open, and when the user leaves while an asynchronous call is still pending. Decide what it does when the data changes while it is on screen, when two states hold at once, when the process sleeps, and when stored data lasts longer or shorter than assumed. Never join translated strings, even whole sentences: use one string with placeholders, since languages differ in spacing and word order and translators need the whole text.

## Run it once the way a user would

Before calling the work done, trigger each new behavior from the real user action, with its own feature flag on and every other flag and setting at the repository's defaults. Find and run the tests and examples that use a unit you changed, not only the ones in files you edited.
