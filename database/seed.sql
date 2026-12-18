-- Optional demo data:  python database/setup_db.py --seed
-- Demo users cannot sign in; they only make the feed look alive.

INSERT IGNORE INTO users (uid, name, email, phone) VALUES
 ('demo-ayesha', 'Ayesha Khan',  'ayesha.demo@example.com', '03001234567'),
 ('demo-bilal',  'Bilal Ahmed',  'bilal.demo@example.com',  '03111234567'),
 ('demo-hira',   'Hira Malik',   'hira.demo@example.com',   '');

INSERT INTO items (finder_uid, title, description, category, location_found, location_detail, date_found, contact_info, status, created_at) VALUES
 ('demo-ayesha', 'Black leather wallet', 'Black wallet with an ID card and some cash inside. Tell me the name on the card to claim it.', 'Wallet & Money', 'Restaurant / Cafe', 'Food street, table outside the juice shop', CURDATE(), '03001234567', 'available', NOW() - INTERVAL 40 MINUTE),
 ('demo-bilal',  'Samsung phone with blue cover', 'Samsung phone in a dark blue cover, screen locked. Tell me the lock-screen photo to claim it.', 'Electronics', 'Public Transport (bus / metro / train)', 'Metro bus, seat near the back door', CURDATE(), '03111234567', 'available', NOW() - INTERVAL 3 HOUR),
 ('demo-hira',   'Red steel flask bottle', 'Red stainless steel thermos flask, a small dent near the base.', 'Bottles & Lunch', 'Park / Playground', 'Bench beside the jogging track', CURDATE() - INTERVAL 1 DAY, 'hira.demo@example.com', 'available', NOW() - INTERVAL 1 DAY),
 ('demo-ayesha', 'Set of keys with red keychain', 'Three keys on a red keychain, one looks like a bike key.', 'Keys', 'Market / Bazaar', 'Main bazaar, outside the bakery', CURDATE() - INTERVAL 1 DAY, '03001234567', 'available', NOW() - INTERVAL 26 HOUR),
 ('demo-bilal',  'Brown shoulder bag', 'Brown cloth shoulder bag with some notebooks and a charger inside.', 'Bags', 'Railway Station', 'Platform 2, waiting hall', CURDATE() - INTERVAL 2 DAY, '03111234567', 'available', NOW() - INTERVAL 2 DAY),
 ('demo-hira',   'White earbuds case', 'White wireless earbuds charging case, only the left earbud inside.', 'Electronics', 'Shopping Mall', 'Food court, 3rd floor', CURDATE() - INTERVAL 3 DAY, 'hira.demo@example.com', 'available', NOW() - INTERVAL 3 DAY),
 ('demo-ayesha', 'National ID card', 'ID card found on the pavement. Tell me the name and date of birth on it to claim it.', 'ID & Cards', 'Street / Main Road', 'Near the main roundabout, bus stop side', CURDATE() - INTERVAL 4 DAY, '03001234567', 'returned', NOW() - INTERVAL 4 DAY),
 ('demo-bilal',  'White raglan sweatshirt', 'White sweatshirt with black sleeves and a big number 1 print, size M, left on a seat.', 'Clothing', 'Cinema / Stadium / Event', 'Cinema hall 2, third row from the front', CURDATE() - INTERVAL 5 DAY, '03111234567', 'available', NOW() - INTERVAL 5 DAY);

INSERT INTO item_history (item_id, event_type, message, created_at)
SELECT i.item_id, 'posted', CONCAT('Posted by ', u.name, ' - found at ', i.location_found), i.created_at
FROM items i JOIN users u ON u.uid = i.finder_uid
WHERE i.finder_uid LIKE 'demo-%'
  AND NOT EXISTS (SELECT 1 FROM item_history h WHERE h.item_id = i.item_id);

INSERT INTO item_history (item_id, event_type, message, created_at)
SELECT i.item_id, 'returned', 'Item handed back to its owner', i.created_at + INTERVAL 1 DAY
FROM items i
WHERE i.finder_uid LIKE 'demo-%' AND i.status = 'returned'
  AND NOT EXISTS (SELECT 1 FROM item_history h WHERE h.item_id = i.item_id AND h.event_type = 'returned');
