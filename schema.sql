-- FaithWalk database setup.
-- Run this once against a new, empty database named faithwalk.
SET client_encoding = 'UTF8';
BEGIN;

CREATE TABLE categories (
    category_id   SERIAL PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE bible_verses (
    verse_id       SERIAL PRIMARY KEY,
    reference      VARCHAR(100) NOT NULL,
    verse_text     TEXT NOT NULL,
    devotional     TEXT,
    display_date   DATE UNIQUE,
    rotation_order INTEGER
);

CREATE TABLE journal_entries (
    entry_id    SERIAL PRIMARY KEY,
    title       VARCHAR(200) NOT NULL,
    content     TEXT NOT NULL,
    category_id INTEGER REFERENCES categories(category_id),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    verse_id    INTEGER REFERENCES bible_verses(verse_id) ON DELETE RESTRICT
);

CREATE TABLE journal_edit_history (
    history_id SERIAL PRIMARY KEY,
    entry_id   INTEGER REFERENCES journal_entries(entry_id) ON DELETE CASCADE,
    edited_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Journal list and date filters on the report
CREATE INDEX idx_journal_created_at ON journal_entries (created_at);
-- Report filtered by category, with or without dates
CREATE INDEX idx_journal_category_date ON journal_entries (category_id, created_at);
-- Entries linked to a verse
CREATE INDEX idx_journal_verse_id ON journal_entries (verse_id);

INSERT INTO categories (category_name) VALUES
    ('Faith'),
    ('Anxiety'),
    ('Relationships'),
    ('Career'),
    ('Gratitude'),
    ('Family'),
    ('School'),
    ('Daily Verse Reflection');

INSERT INTO bible_verses (rotation_order, reference, verse_text, devotional) VALUES
    (1, 'Philippians 4:13', 'I can do all things through Christ which strengtheneth me.',
     'Remember that your strength comes from Christ.'),
    (2, 'Matthew 5:16', 'Let your light shine before others, so that they may see your good works and give glory to your Father who is in heaven.',
     'Let your kindness point others toward God. Offer one quiet act of service today and trust him with its effect.'),
    (3, 'Song of Solomon 4:7', 'You are altogether beautiful, my love; there is no flaw in you.',
     'Receive the love of God with gratitude. You can treat yourself and others with tenderness because each person has dignity before him.'),
    (4, 'Deuteronomy 31:6', 'Be strong and courageous. Do not be afraid or terrified because of them, for the Lord your God goes with you; he will never leave you nor forsake you.',
     'Courage grows when we remember who walks beside us. Bring your fear to God and take the next faithful step.'),
    (5, 'Job 22:28', 'You will succeed in whatever you choose to do, and light will shine on the road ahead of you.',
     'Bring your hopes before God with humility. Seek his wisdom as you choose a path and trust his light for each step.'),
    (6, '2 Corinthians 5:7', 'For we walk by faith, not by sight.',
     'Faith does not require seeing the whole journey. Trust Christ with what is hidden and obey what he has made clear.'),
    (7, 'Isaiah 60:22', 'At the right time, I, the Lord, will make it happen.',
     'Waiting can become a place of prayer. Entrust your timing to the Lord and remain faithful in the work before you.'),
    (8, 'Romans 12:2', 'Do not conform to the pattern of this world, but be transformed by the renewing of your mind. Then you will be able to test and approve what God''s will is, his good, pleasing and perfect will.',
     'Give God room to renew your thoughts today. Let prayer and Scripture shape the choices you make.'),
    (9, 'Psalm 56:11', 'In God I trust and am not afraid. What can man do to me?',
     'Name the fear that weighs on you and place it before God. His presence offers courage even when circumstances remain difficult.'),
    (10, 'Proverbs 13:20', 'Whoever walks with the wise becomes wise, but the companion of fools will suffer harm.',
     'Choose companions who encourage wisdom and kindness. Ask God to help you become that kind of friend too.'),
    (11, 'Proverbs 16:9', 'We can make our plans, but the Lord determines our steps.',
     'Make your plans with care and hold them with open hands. Invite the Lord to guide your next step.'),
    (12, 'Proverbs 4:23', 'Above all else, guard your heart, for everything you do flows from it.',
     'Notice what you allow to shape your heart. Make space for what draws you toward truth, peace, and love.'),
    (13, '2 Timothy 2:22', 'Flee also youthful lusts; but pursue righteousness, faith, love, peace with those who call on the Lord out of a pure heart.',
     'Turn toward what is good with the help of faithful community. Pursue Christ through practical choices of love and peace.'),
    (14, '2 Chronicles 15:7', 'But as for you, be strong and do not give up, for your work will be rewarded.',
     'Faithfulness matters even when progress feels small. Ask God for strength to continue the good work before you.'),
    (15, 'John 13:7', 'Jesus replied, "You don''t understand now what I am doing, but someday you will."',
     'You may not understand this season yet. Bring your questions to Jesus and practice trust one day at a time.'),
    (16, 'Matthew 6:34', 'Therefore do not worry about tomorrow, for tomorrow will worry about itself. Each day has enough trouble of its own.',
     'God meets you in the needs of today. Release tomorrow in prayer and attend to the next loving thing you can do.'),
    (17, 'Genesis 50:20', 'You intended to harm me, but God intended it for good to accomplish what is now being done, the saving of many lives.',
     'God can work toward good even amid human wrongdoing. Ask him for healing and wisdom without denying the pain you have experienced.'),
    (18, '1 John 4:18', 'There is no fear in love; but perfect love casts out fear, because fear involves torment. But he who fears has not been perfected in love.',
     'Let the love of God meet the places where fear has settled. Rest in his care and extend that care to someone else.'),
    (19, 'Psalm 13:2', 'How long must I wrestle with my thoughts and day after day have sorrow in my heart? How long will my enemy triumph over me?',
     'Honest lament belongs in a life of faith. Tell God your sorrow and let your questions become prayer.'),
    (20, 'Song of Solomon 3:4', 'I have found the one whom my soul loves.',
     'Give thanks for love that brings joy and belonging. Ask God to help you cherish others with patience and faithfulness.'),
    (21, 'Joshua 24:15', 'But if serving the Lord seems undesirable to you, then choose for yourselves this day whom you will serve, whether the gods your ancestors served beyond the Euphrates, or the gods of the Amorites, in whose land you are living. But as for me and my household, we will serve the Lord.',
     'Serving the Lord begins with daily choices. Invite your household to practice kindness, prayer, and faithful service together.'),
    (22, 'Romans 7:19', 'For I do not do the good I want to do, but the evil I do not want to do; this I keep on doing.',
     'Bring your struggles honestly to Christ. Ask for grace to begin again and seek support for the changes you need.'),
    (23, '1 Corinthians 16:14', 'Do everything in love.',
     'Let love shape both your words and your actions today. A small act done with care can become a faithful offering.'),
    (24, 'Proverbs 3:5', 'Trust in the LORD with all thine heart; and lean not unto thine own understanding.',
     'Trust God even when you cannot see the entire path ahead.'),
    (25, 'Jeremiah 29:11', 'For I know the thoughts that I think toward you, saith the LORD, thoughts of peace, and not of evil, to give you an expected end.',
     'God has not forgotten you. Continue trusting His guidance.'),
    (26, 'Psalm 46:10', 'Be still, and know that I am God.',
     'Take time today to be still and reflect on God.'),
    (27, 'Matthew 6:33', 'But seek ye first the kingdom of God, and his righteousness; and all these things shall be added unto you.',
     'Put God first in your decisions today.');

COMMIT;
