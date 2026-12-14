-- Compare each month with the original reference CSV.
DECLARE
  n NUMBER;
  PROCEDURE check_month(m DATE, expected NUMBER) IS
  BEGIN
    IF pkg_budget.get_net_spend(m) <> expected THEN
      RAISE_APPLICATION_ERROR(-20002, 'Monthly total mismatch for ' || TO_CHAR(m, 'YYYY-MM'));
    END IF;
  END;
BEGIN
  check_month(DATE '2025-01-01', 21453.95);
  check_month(DATE '2025-02-01', 25204.26);
  check_month(DATE '2025-03-01', 27122.45);
  check_month(DATE '2025-04-01', 23042.65);
  check_month(DATE '2025-05-01', 24387.95);
  check_month(DATE '2025-06-01', 21547.06);
  check_month(DATE '2025-07-01', 22555.73);
  check_month(DATE '2025-08-01', 24076.55);
  check_month(DATE '2025-09-01', 23901.21);
  check_month(DATE '2025-10-01', 24997.63);
  check_month(DATE '2025-11-01', 22791.46);
  check_month(DATE '2025-12-01', 30677.63);

  SELECT COUNT(*) INTO n FROM budget_alert
  WHERE scope = 'OVERALL' AND status = 'BREACH';
  IF n <> 2 THEN
    RAISE_APPLICATION_ERROR(-20003, 'Expected two monthly breaches');
  END IF;

  SELECT COUNT(*) INTO n FROM budget_alert
  WHERE scope = 'OVERALL' AND status = 'BREACH'
    AND ((month_start = DATE '2025-03-01' AND overspend_amount = 1122.45)
      OR (month_start = DATE '2025-12-01' AND overspend_amount = 4677.63));
  IF n <> 2 THEN
    RAISE_APPLICATION_ERROR(-20004, 'Check March and December alerts');
  END IF;
  DBMS_OUTPUT.PUT_LINE('All 12 totals and both monthly breaches matched.');
END;
/
