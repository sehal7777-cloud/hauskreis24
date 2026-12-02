"""Shared notice strip: owners write, management reads, author/admin deletes."""
from datetime import date
from flask import request,jsonify,abort

def install_notices(app,db,auth,audit,now,preview,limited):
    with db() as c:c.execute('''CREATE TABLE IF NOT EXISTS community_notices(
        id INTEGER PRIMARY KEY AUTOINCREMENT,body TEXT NOT NULL,event_date TEXT NOT NULL DEFAULT '',
        author_id INTEGER NOT NULL,author_name TEXT NOT NULL,created TEXT NOT NULL)''')

    @app.get('/api/notices')
    @auth()
    def notice_list():
        u=request.user
        if u['role'] not in ['admin','member','management']:abort(403)
        try:before=int(request.args.get('before','0'))
        except (ValueError,TypeError):abort(400)
        if before<0:abort(400)
        with db() as c:
            items=[dict(r) for r in c.execute('SELECT * FROM community_notices '+('WHERE id<? ' if before else '')+'ORDER BY id DESC LIMIT 51',(before,) if before else ())]
        more=len(items)>50;items=items[:50]
        for item in items:item['can_delete']=u['role']=='admin' or (u['role']=='member' and item['author_id']==u['id'])
        return jsonify(notices=items,next_before=items[-1]['id'] if more else None)

    @app.post('/api/notices')
    @auth('content')
    def notice_create():
        if preview:abort(403,description='Informationen mit echten Inhalten nur in der geschützten Installation speichern.')
        j=request.get_json(silent=True) or {};body=j.get('body');event=j.get('event_date','')
        if not isinstance(body,str) or not 1<=len(body.strip())<=5000 or any(ord(x)<32 and x not in '\n\r\t' for x in body):abort(400,description='Bitte einen Informationstext mit 1 bis 5000 Zeichen eingeben.')
        if not isinstance(event,str):abort(400)
        if event:
            try:
                if date.fromisoformat(event).isoformat()!=event:raise ValueError()
            except ValueError:abort(400,description='Veranstaltungsdatum bitte als gültiges Datum eingeben.')
        limited('notice-create-'+str(request.user['id']),20,3600)
        with db() as c:
            cur=c.execute('INSERT INTO community_notices(body,event_date,author_id,author_name,created) VALUES(?,?,?,?,?)',(body.strip(),event,request.user['id'],request.user['name'],now()));nid=cur.lastrowid
            audit(c,'notice_created',f'Information {nid}; keine Nachrichtentexte im Prüfprotokoll')
        return jsonify(ok=True,id=nid)

    @app.post('/api/notices/<int:nid>/delete')
    @auth('content')
    def notice_delete(nid):
        if preview:abort(403)
        if (request.get_json(silent=True) or {}).get('confirm') is not True:abort(400,description='Entfernen ausdrücklich bestätigen.')
        with db() as c:
            c.execute('BEGIN IMMEDIATE');item=c.execute('SELECT * FROM community_notices WHERE id=?',(nid,)).fetchone()
            if not item:abort(404)
            if request.user['role']!='admin' and item['author_id']!=request.user['id']:abort(403)
            c.execute('DELETE FROM community_notices WHERE id=?',(nid,));audit(c,'notice_deleted',f'Information {nid}; Inhalt entfernt')
        return jsonify(ok=True)
