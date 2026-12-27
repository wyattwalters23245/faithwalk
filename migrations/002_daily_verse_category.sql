-- Run through migrate.py for backup and transaction handling.
-- Serialize category writes so repeated/concurrent runs cannot add duplicates.
LOCK TABLE categories IN SHARE ROW EXCLUSIVE MODE;
INSERT INTO categories (category_name)
SELECT 'Daily Verse Reflection'
WHERE NOT EXISTS (
    SELECT 1 FROM categories WHERE category_name = 'Daily Verse Reflection'
);
