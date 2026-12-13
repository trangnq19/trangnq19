-- people transacting in an account in a month can be fewer than its members, never more.
-- (members who have since left still appear in the snapshot with is_active = false)
SELECT a.account_id, a.month, a.transacting_people, m.members
FROM account_month AS a
JOIN (SELECT account_id, COUNT(*) AS members FROM membership GROUP BY 1) AS m USING (account_id)
WHERE a.transacting_people > m.members
