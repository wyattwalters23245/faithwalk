"""Back up, inspect and safely extend the existing FaithWalk database."""
import json
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from datetime import datetime
from app import get_db_connection

ROOT = Path(__file__).resolve().parent


def migrate(category_only=False):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT column_name, data_type, is_nullable FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = 'bible_verses' ORDER BY ordinal_position")
            print('Existing verse schema:', cur.fetchall())
            cur.execute('SELECT verse_id, reference, display_date FROM bible_verses ORDER BY verse_id')
            print('Existing verse IDs, references and dates:', cur.fetchall())
    pg_dump = shutil.which('pg_dump')
    if not pg_dump:
        for version in ('18', '17'):
            candidate = Path('C:/Program Files/PostgreSQL') / version / 'bin/pg_dump.exe'
            if candidate.exists():
                pg_dump = str(candidate)
                break
    if not pg_dump:
        raise RuntimeError('pg_dump is required. No schema changes were made.')
    backup = ROOT / 'backups' / ('database-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '.dump')
    backup.parent.mkdir(exist_ok=True)
    env = os.environ.copy()
    env['PGPASSWORD'] = env['FAITHWALK_DB_PASSWORD']
    subprocess.run([pg_dump, '-h', 'localhost', '-p', '5432', '-U', 'postgres',
                    '-d', 'faithwalk', '-Fc', '-f', str(backup)], env=env, check=True)
    print('Database backup:', backup)
    if category_only:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute((ROOT / 'migrations/002_daily_verse_category.sql').read_text())
        print('Daily Verse Reflection category ready. Existing entries unchanged.')
        return
    verses = json.loads((ROOT / 'migrations/verses.json').read_text(encoding='utf-8-sig'))
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute((ROOT / 'migrations/001_dark_reflections.sql').read_text())
            cur.execute('SELECT verse_id, reference FROM bible_verses ORDER BY rotation_order NULLS LAST, verse_id')
            existing = cur.fetchall()
            def normalized(reference):
                return ' '.join(reference.lower().split()).replace('solomon ', 'song of solomon ') if reference.lower().startswith('solomon ') else ' '.join(reference.lower().split())
            selected = []
            for position, verse in enumerate([{'reference': 'Philippians 4:13'}] + verses):
                aliases = {normalized(verse['reference'])}
                if verse['reference'] == '1 Corinthians 16:14':
                    aliases.add('corinthians 16:14')
                found = next((row for row in existing if normalized(row['reference']) in aliases), None)
                if found:
                    verse_id = found['verse_id']
                    # Preserve all existing text and devotionals, including intentional blanks.
                    if found['reference'] != verse['reference']:
                        cur.execute('UPDATE bible_verses SET reference = %s WHERE verse_id = %s',
                                    (verse['reference'], verse_id))
                else:
                    if position == 0:
                        raise RuntimeError('Philippians 4:13 is missing. Migration rolled back; add the original verse first.')
                    cur.execute('INSERT INTO bible_verses (reference, verse_text, devotional) VALUES (%s, %s, %s) RETURNING verse_id',
                                (verse['reference'], verse['verse_text'], verse['devotional']))
                    verse_id = cur.fetchone()['verse_id']
                selected.append(verse_id)
            selected.extend(row['verse_id'] for row in existing if row['verse_id'] not in selected)
            for order, verse_id in enumerate(selected, 1):
                cur.execute('UPDATE bible_verses SET rotation_order = %s WHERE verse_id = %s', (order, verse_id))
            cur.execute((ROOT / 'migrations/002_daily_verse_category.sql').read_text())
    print('Migration committed. Existing IDs, verse content and journal data preserved.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--category-only', action='store_true',
                        help='Back up and add the daily verse category without changing verse rotation.')
    migrate(category_only=parser.parse_args().category_only)
