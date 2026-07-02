-- =====================================================
--  kukutype 测试数据种子脚本 (SQLite 兼容版本)
--  执行方式: sqlite3 data/kukutype.db < seed_data.sql
--  或者通过 Python 脚本执行: python scripts/init_db.py
-- =====================================================

-- =====================================================
--  1. 插入用户 (密码: 123456 bcrypt hash)
-- =====================================================
INSERT INTO users (username, password_hash, nickname, role, settings) VALUES
('admin', '$2b$12$LJ3m4faA3t0r0XU5eKcH/.n8PwM1sQd3Qe3fJ3H3m3n3P3q3R3s3T', 'Admin', 'registered', '{"theme":"dark","soundEnabled":true}'),
('typemaster', '$2b$12$LJ3m4faA3t0r0XU5eKcH/.n8PwM1sQd3Qe3fJ3H3m3n3P3q3R3s3T', 'Typing Master', 'registered', '{"theme":"light","soundEnabled":false}'),
('speedking', '$2b$12$LJ3m4faA3t0r0XU5eKcH/.n8PwM1sQd3Qe3fJ3H3m3n3P3q3R3s3T', 'Speed King', 'vip', '{"theme":"dark","soundEnabled":true,"autoNext":true}'),
('beginner', NULL, 'Beginner', 'guest', '{}'),
('chinese_typist', '$2b$12$LJ3m4faA3t0r0XU5eKcH/.n8PwM1sQd3Qe3fJ3H3m3n3P3q3R3s3T', '中文打字员', 'registered', '{"theme":"light","soundEnabled":true}');

-- =====================================================
--  2. 插入文章分类
-- =====================================================
INSERT INTO article_categories (name, lang) VALUES
('English Stories', 'en'),
('English Essays', 'en'),
('Tech Articles', 'en'),
('Chinese Classic', 'cn'),
('Chinese Modern', 'cn'),
('Poetry', 'cn');

-- =====================================================
--  3. 插入英文文章
-- =====================================================
INSERT INTO articles (title, content, lang, category_id, author_id, is_public, difficulty, char_count, word_count, ai_generated) VALUES
('The Quick Brown Fox', 'The quick brown fox jumps over the lazy dog. This sentence contains every letter of the alphabet at least once. It is often used to test typing skills and font displays around the world.', 'en', 1, 1, 1, 'easy', 184, 33, 0),
('Technology Today', 'Artificial intelligence is transforming the world as we know it. From self-driving cars to smart homes, AI is becoming an integral part of our daily lives. Machine learning algorithms are constantly improving, making systems smarter and more efficient every day.', 'en', 3, 2, 1, 'medium', 223, 39, 0),
('Nature Beauty', 'The beauty of nature is all around us. From the tallest mountains to the smallest flowers, nature provides endless inspiration and wonder. Taking time to appreciate the natural world can bring peace and tranquility to our busy modern lives.', 'en', 1, 1, 1, 'easy', 195, 35, 0),
('Programming Life', 'Programming is both an art and a science. Writing clean, efficient code requires practice and discipline. Every bug fixed and every feature implemented is a step towards mastery. Keep coding, keep learning.', 'en', 3, 2, 1, 'medium', 175, 31, 0),
('Reading Books', 'Reading is a gateway to knowledge and imagination. Good books can transport us to different worlds, teach us new ideas, and inspire us to become better versions of ourselves. Make reading a daily habit.', 'en', 2, 1, 1, 'easy', 162, 29, 0),
('The Importance of Practice', 'Practice makes perfect. This age-old saying holds true for almost every skill in life. Whether you are learning to type, play an instrument, or master a new language, consistent practice is the key to improvement. Do not be discouraged by slow progress.', 'en', 2, 3, 1, 'hard', 248, 44, 0),
('Ocean Exploration', 'The ocean covers more than seventy percent of our planet surface, yet we have explored less than five percent of it. Deep sea creatures live in complete darkness, surviving under immense pressure. The ocean holds many mysteries waiting to be discovered by future scientists.', 'en', 1, 1, 1, 'medium', 229, 42, 0);

-- =====================================================
--  4. 插入中文文章
-- =====================================================
INSERT INTO articles (title, content, lang, category_id, author_id, is_public, difficulty, char_count, word_count, ai_generated) VALUES
('静夜思', '床前明月光，疑是地上霜。举头望明月，低头思故乡。', 'cn', 6, 5, 1, 'easy', 26, 4, 0),
('科技改变生活', '随着科技的飞速发展，我们的生活方式发生了巨大变化。智能手机让沟通变得更加便捷，人工智能正在改变各行各业。', 'cn', 3, 5, 1, 'medium', 52, 13, 0),
('春晓', '春眠不觉晓，处处闻啼鸟。夜来风雨声，花落知多少。', 'cn', 6, 5, 1, 'easy', 22, 4, 0),
('学习的重要性', '学习是一个持续终身的过程。在这个快速变化的时代，只有不断学习新知识和新技能，才能跟上时代的步伐。打字也是一样，需要勤加练习才能提高速度和准确率。', 'cn', 5, 5, 1, 'medium', 72, 18, 0),
('登鹳雀楼', '白日依山尽，黄河入海流。欲穷千里目，更上一层楼。', 'cn', 6, 5, 1, 'easy', 24, 4, 0);

-- =====================================================
--  5. 插入用户统计数据
-- =====================================================
INSERT INTO user_stats (user_id, total_typing_time, total_chars, total_words, avg_wpm, avg_accuracy, best_wpm, best_accuracy, tests_completed, competitions_won) VALUES
(1, 3600, 50000, 10000, 65, 95.5, 85, 99.2, 150, 5),
(2, 7200, 120000, 24000, 82, 97.8, 110, 99.8, 320, 12),
(3, 1800, 15000, 3000, 45, 88.2, 60, 95.5, 45, 0),
(4, 300, 2000, 400, 32, 82.5, 45, 90.0, 8, 0),
(5, 5400, 80000, 16000, 58, 96.2, 78, 98.8, 200, 3);

-- =====================================================
--  6. 插入打字成绩记录
--  SQLite 日期函数: datetime('now', '-5 days') 等价于 MySQL 的 DATE_SUB(NOW(), INTERVAL 5 DAY)
-- =====================================================
INSERT INTO scores (user_id, article_id, test_type, duration, wpm, accuracy, error_chars, typed_text, created_at) VALUES
(1, 1, 'en', 60, 72, 96.5, '{"fox":2,"dog":1}', 'The quick brown fox jumps over the lazy dog...', datetime('now', '-5 days')),
(1, 2, 'en', 60, 68, 94.2, '{"intelligence":3,"algorithms":2}', 'Artificial intelligence is transforming...', datetime('now', '-4 days')),
(1, 8, 'cn', 60, 45, 92.8, '{"疑":1,"霜":1}', '床前明月光...', datetime('now', '-3 days')),
(2, 2, 'en', 60, 95, 98.1, '{"transforming":1}', 'Artificial intelligence is transforming the world...', datetime('now', '-5 days')),
(2, 4, 'en', 60, 105, 99.2, NULL, 'Programming is both an art and a science...', datetime('now', '-4 days')),
(2, 9, 'cn', 60, 68, 97.5, NULL, '随着科技的飞速发展...', datetime('now', '-3 days')),
(2, 7, 'en', 60, 110, 99.8, NULL, 'The ocean covers more than seventy percent...', datetime('now', '-2 days')),
(3, 1, 'en', 60, 42, 87.8, '{"quick":3,"brown":2,"jumps":2}', 'The quick brown fox...', datetime('now', '-2 days')),
(3, 3, 'en', 60, 48, 90.5, '{"mountains":2,"tranquility":3}', 'The beauty of nature...', datetime('now', '-1 days')),
(4, 1, 'en', 60, 35, 82.0, '{"quick":5,"brown":4,"lazy":3}', 'The quick brown fox...', datetime('now', '-1 days')),
(5, 8, 'cn', 60, 52, 95.5, '{"霜":2,"故":1}', '床前明月光，疑是地上霜...', datetime('now', '-4 days')),
(5, 10, 'cn', 60, 48, 94.2, '{"啼":1,"落":2}', '春眠不觉晓...', datetime('now', '-2 days')),
(1, 5, 'en', 60, 75, 96.8, NULL, 'Reading is a gateway to knowledge...', datetime('now', '-1 days')),
(3, 5, 'en', 60, 52, 89.5, '{"gateway":2,"imagination":3}', 'Reading is a gateway...', datetime('now', '-6 hours')),
(5, 12, 'cn', 60, 55, 96.8, NULL, '学习是一个持续终身的过程...', datetime('now'));
