# Conclusion

The T20 Cricket Match Management System was evaluated using equivalence partitioning, boundary value analysis, decision tables, and state transition testing. The suite exercised validation, scoring and bowling rules, match progression, and tournament standings.

The [recorded pytest run](software-testing-portfolio/05_Test_Execution_Reports/pytest_run_output.txt) shows 39 tests passed and 84% statement coverage. The [recorded Postman run](software-testing-portfolio/05_Test_Execution_Reports/newman_run_output.txt) shows eight requests and nine passing assertions.

The [defect log](software-testing-portfolio/06_Defect_Reports/Defect_Log.md) records fixes for lowercase team codes being accepted and the dashboard returning HTTP 500. A separate test-script correction made the all-out scenario alternate bowlers across overs so the test could exercise the intended match outcome.
