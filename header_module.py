"""Persistent per-user unread chat counts. No mail delivery or role changes."""
from flask import request,jsonify,abort

def install_header(app,db,auth):
    with db() as c:
        c.executescript('''
CREATE TABLE IF NOT EXISTS chat_notice_events(seq INTEGER PRIMARY KEY AUTOINCREMENT,topic_id INTEGER NOT NULL,comment_id INTEGER,user_id INTEGER NOT NULL);
CREATE UNIQUE INDEX IF NOT EXISTS chat_notice_root ON chat_notice_events(topic_id) WHERE comment_id IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS chat_notice_comment ON chat_notice_events(comment_id) WHERE comment_id IS NOT NULL;
CREATE TABLE IF NOT EXISTS chat_notice_reads(user_id INTEGER NOT NULL,topic_id INTEGER NOT NULL,cursor INTEGER NOT NULL DEFAULT 0,PRIMARY KEY(user_id,topic_id));
CREATE TRIGGER IF NOT EXISTS chat_notice_topic AFTER INSERT ON topics BEGIN
INSERT INTO chat_notice_events(topic_id,user_id) VALUES(NEW.id,NEW.user_id);
END;
CREATE TRIGGER IF NOT EXISTS chat_notice_reply AFTER INSERT ON comments BEGIN
INSERT INTO chat_notice_events(topic_id,comment_id,user_id) VALUES(NEW.topic_id,NEW.id,NEW.user_id);
END;
CREATE TRIGGER IF NOT EXISTS chat_notice_reply_deleted AFTER DELETE ON comments BEGIN
DELETE FROM chat_notice_events WHERE comment_id=OLD.id;
END;
CREATE TRIGGER IF NOT EXISTS chat_notice_topic_deleted AFTER DELETE ON topics BEGIN
DELETE FROM chat_notice_events WHERE topic_id=OLD.id;
DELETE FROM chat_notice_reads WHERE topic_id=OLD.id;
END;
CREATE TRIGGER IF NOT EXISTS chat_notice_user_deleted AFTER INSERT ON account_deletions BEGIN
DELETE FROM chat_notice_reads WHERE user_id=NEW.user_id;
END;
INSERT OR IGNORE INTO chat_notice_events(topic_id,user_id) SELECT id,user_id FROM topics;
INSERT OR IGNORE INTO chat_notice_events(topic_id,comment_id,user_id) SELECT topic_id,id,user_id FROM comments;
''')
    @app.get('/api/chat/unread')
    @auth()
    def chat_unread():
        with db() as c:
            rows=[dict(r) for r in c.execute('''SELECT e.topic_id,COUNT(*) AS unread FROM chat_notice_events e
LEFT JOIN chat_notice_reads r ON r.topic_id=e.topic_id AND r.user_id=?
WHERE e.user_id!=? AND e.seq>COALESCE(r.cursor,0) GROUP BY e.topic_id''',(request.user['id'],request.user['id']))]
        return jsonify(unread=sum(r['unread'] for r in rows),topics=rows)
    @app.post('/api/topics/<int:tid>/read')
    @auth()
    def chat_read(tid):
        cursor=(request.get_json(silent=True) or {}).get('cursor')
        if type(cursor)!=int or cursor<0:abort(400)
        with db() as c:
            c.execute('BEGIN IMMEDIATE')
            if not c.execute('SELECT id FROM topics WHERE id=?',(tid,)).fetchone():abort(404)
            maximum=c.execute('SELECT COALESCE(MAX(seq),0) FROM chat_notice_events WHERE topic_id=?',(tid,)).fetchone()[0]
            if cursor>maximum:abort(400)
            c.execute('INSERT INTO chat_notice_reads VALUES(?,?,?) ON CONFLICT(user_id,topic_id) DO UPDATE SET cursor=MAX(cursor,excluded.cursor)',(request.user['id'],tid,cursor))
        return jsonify(ok=True)
