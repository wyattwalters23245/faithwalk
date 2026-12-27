"""Offline checks. Real PostgreSQL checks remain in verify_frontend.py."""
from datetime import date, timedelta, datetime
import json
from pathlib import Path
import unittest
from unittest.mock import MagicMock, patch
import app as faithwalk


class ReflectionTests(unittest.TestCase):
    def setUp(self):
        self.verses = [{'verse_id': i, 'reference': ref, 'verse_text': '<script>example</script>',
                        'devotional': 'Test devotional'} for i, ref in enumerate(
                            ['Philippians 4:13', 'Matthew 5:16', 'Song of Solomon 4:7'], 1)]

    def test_rotation(self):
        cursor = MagicMock()
        for size in (3, 23, 365):
            verses = list(range(size))
            cursor.fetchall.return_value = verses
            for days in (-1, 0, 1, 2, size - 1, size, size + 1, 72, 73, 438):
                when = faithwalk.ROTATION_ANCHOR + timedelta(days=days)
                self.assertEqual(faithwalk.daily_verse(cursor, when), days % size)
                self.assertEqual(faithwalk.daily_verse(cursor, when), days % size)
        cursor.fetchall.return_value = []
        self.assertIsNone(faithwalk.daily_verse(cursor, date(2026, 10, 20)))

    def test_requested_sequence(self):
        cursor = MagicMock()
        cursor.fetchall.return_value = self.verses
        for day, ref in enumerate(['Philippians 4:13', 'Matthew 5:16', 'Song of Solomon 4:7']):
            self.assertEqual(faithwalk.daily_verse(cursor, date(2026, 10, 20) + timedelta(days=day))['reference'], ref)

    def test_seed_content(self):
        verses = json.loads(Path('migrations/verses.json').read_text(encoding='utf-8-sig'))
        self.assertEqual(len(verses), 22)
        self.assertEqual(len({v['reference'] for v in verses}), 22)
        self.assertEqual(verses[0]['reference'], 'Matthew 5:16')
        self.assertEqual(verses[-1]['reference'], '1 Corinthians 16:14')
        for verse in verses:
            self.assertNotIn('\u2014', verse['verse_text'] + verse['devotional'])
            self.assertTrue(verse['devotional'])

    def test_reflection_editor_and_history(self):
        from flask import render_template
        verse = self.verses[0]
        entry = dict(entry_id=1, title='Reflection', content='<script>unsafe</script>',
                     category_id=1, category_name='Faith', created_at=datetime(2026, 10, 20), **verse)
        with faithwalk.app.test_request_context('/'):
            html = render_template('journal.html', categories=[dict(category_id=1, category_name='Faith')],
                                   entries=[entry], reflection_verse=verse)
            self.assertIn('name="verse_id" value="1"', html)
            self.assertIn('My Reflection', html)
            self.assertIn('Philippians 4:13', html)
            self.assertNotIn('<script>', html)
            html = render_template('edit_journal.html', entry=entry, categories=[])
            self.assertIn('Philippians 4:13', html)
            self.assertNotIn('name="verse_id"', html)

    def test_saved_id_and_regular_entry(self):
        connection = MagicMock()
        cursor = connection.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.fetchone.return_value = self.verses[0]
        with patch.object(faithwalk, 'get_db_connection', return_value=connection):
            client = faithwalk.app.test_client()
            for verse_id in ('1', None):
                data = dict(title='Test', content='My reflection', category_id='1')
                if verse_id:
                    data['verse_id'] = verse_id
                self.assertEqual(client.post('/journal/add', data=data).status_code, 302)
                args = cursor.execute.call_args.args
                self.assertIn('VALUES (%s, %s, %s, %s)', args[0])
                self.assertEqual(args[1][-1], 1 if verse_id else None)

    def test_update_keeps_verse_and_history_transaction(self):
        connection = MagicMock()
        cursor = connection.__enter__.return_value.cursor.return_value.__enter__.return_value
        cursor.rowcount = 1
        with patch.object(faithwalk, 'get_db_connection', return_value=connection):
            response = faithwalk.app.test_client().post('/journal/update/1', data={
                'title': 'Updated', 'content': 'Thoughts', 'category_id': '1', 'verse_id': '999'})
        self.assertEqual(response.status_code, 302)
        queries = [call.args[0] for call in cursor.execute.call_args_list]
        self.assertNotIn('verse_id', queries[0])
        self.assertIn('INSERT INTO journal_edit_history', queries[1])
        connection.__exit__.assert_called_once()


if __name__ == '__main__':
    unittest.main()
