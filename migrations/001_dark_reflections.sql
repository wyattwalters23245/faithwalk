-- Executed inside the migration runner's single transaction, after pg_dump.
LOCK TABLE bible_verses, journal_entries IN ACCESS EXCLUSIVE MODE;
ALTER TABLE bible_verses ADD COLUMN IF NOT EXISTS rotation_order INTEGER;
-- Legacy dates remain intact; new rotating verses do not need a display date.
ALTER TABLE bible_verses ALTER COLUMN display_date DROP NOT NULL;
ALTER TABLE journal_entries ADD COLUMN IF NOT EXISTS verse_id INTEGER
    REFERENCES bible_verses(verse_id) ON DELETE RESTRICT;
CREATE INDEX IF NOT EXISTS idx_journal_verse_id ON journal_entries(verse_id);
