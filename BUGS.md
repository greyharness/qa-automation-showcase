# Bugs found

Sauce Demo has a few logins that are broken on purpose. These are what the tests in `tests/ui/test_user_bugs.py` caught. Every user runs the same checks, the ones below are marked as expected failures.

| ID | User | What's wrong | How it shows up | Severity |
|---|---|---|---|---|
| B1 | problem_user | Every product shows the same image | 6 products, 1 image | Low |
| B2 | problem_user | Sorting does nothing | Z to A leaves the list A to Z | Medium |
| B3 | problem_user | Some items can't be added, and Remove doesn't remove | Badge stuck below the real count | High |
| B4 | problem_user | Typing in Last Name writes into First Name | First name ends up "Lee", last name empty, checkout blocked | Critical |
| B5 | error_user | Sorting throws an error popup instead of sorting | Alert, list unchanged | Medium |
| B6 | error_user | Some items can't be added, Remove doesn't work | Badge count wrong | High |
| B7 | error_user | Last Name won't take input, but checkout lets you continue anyway | Order goes through with no last name | High |
| B8 | error_user | Finish button does nothing | Stuck on the overview page | Critical |
| B9 | performance_glitch_user | Login takes about 5 seconds | Over the 2 second limit | Medium |
| B10 | visual_user | Prices on the product list are random | e.g. Backpack shows $0.15 | Critical |

Severity is how I'd rate it if this was a real shop. Anything that stops an order or shows the wrong price is critical.

B7 is the interesting one. Two bugs stacked: the field is broken, and the validation that should catch an empty last name doesn't run for that user. Easy to miss if you only test the happy path.

If any of these get fixed, the matching test passes unexpectedly and CI goes red, so this list has to be updated.
