# Requirement Verification Questions: Module 3a

These questions clarify edge cases and design choices before writing the requirements.

---

## Question 1: What should the tool return when an employee has no claims?

An employee might exist in `employees.csv` but have no rows in `expense_claims.csv`.

- **A.** Return an empty JSON list `[]` *(recommended)*
- **B.** Return an error message
- **C.** Return `null`
- **D.** Other (please describe)

**Recommendation:** A. An empty list is the standard way to say "no results," and the tests expect a list that can be iterated.

**[Answer]:**A

---

## Question 2: How should the tool handle an employee ID that is not in employees.csv?

For example, the asker is "E999" but that ID is not in `employees.csv`.

- **A.** Return an empty list, same as an employee with no claims *(recommended)*
- **B.** Return an error that says the employee ID is unknown
- **C.** Other (please describe)

**Recommendation:** A. The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is simpler than checking two CSV files.

**[Answer]:**A

---

## Question 3: Should the tool check that the employee ID is valid before searching claims?

That is, should it read `employees.csv` to confirm the asker exists?

- **A.** No, just search `expense_claims.csv` for matching rows *(recommended)*
- **B.** Yes, check `employees.csv` first and fail if the ID is not there
- **C.** Other (please describe)

**Recommendation:** A. Question 2's answer makes this check unnecessary, and it keeps the code simpler.

**[Answer]:**A

---

## Question 4: What error message should appear when no asker_id is in the request's _meta?

The test expects the word "asker" in the error message.

- **A.** "No asker_id in request metadata" *(recommended)*
- **B.** "Missing asker information"
- **C.** "Cannot determine who is asking"
- **D.** Other (please describe)

**Recommendation:** A. It's clear and matches the test's expectation.

**[Answer]:**A

---

## Question 5: Should amounts in the JSON be returned as numbers or strings?

The CSV has amounts like `650` and `4200`.

- **A.** Return as numbers: `{"amount": 650}` *(recommended)*
- **B.** Return as strings: `{"amount": "650"}`
- **C.** Other (please describe)

**Recommendation:** A. Numbers are easier for the AI model to compare or sum, and JSON supports numbers naturally.

**[Answer]:**A

---

## Question 6: Should the tool include all columns from expense_claims.csv in the returned JSON?

The CSV has: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

- **A.** Yes, include all columns *(recommended)*
- **B.** No, exclude `decided_by` (it's internal)
- **C.** No, only include the columns the test checks for
- **D.** Other (please describe)

**Recommendation:** A. All fields give the model the most context to answer questions. `decided_by` could be useful (e.g., "Who approved my claims?").

**[Answer]:**A

---

## Assumptions

Based on the task description and tests, I'm assuming:

1. **"Newest first" means by `submitted_on` date**, descending. The test for E012 expects `["EXP-0031", "EXP-0027"]`, which is newest `submitted_on` first (2026-12-02 before 2026-11-21).

2. **The CSV files are small and can be read on every call.** There's no caching needed.

3. **The tool will use Python's `csv` module** to read the data files, following the pattern of handbook_search.py if it loads data from disk.

4. **Date formats in the CSV are already YYYY-MM-DD**, so no conversion is needed.

5. **The error for missing asker_id should be a standard Python exception**, not a custom MCP error code.

If any assumption is wrong, please note it in your answer.

---

Please fill in `[Answer]:` for each question. I'll use your answers to write the requirements.
