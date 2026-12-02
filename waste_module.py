"""Verified official address snapshots; no inferred recurrence or third-party feeds."""
import json,io
from pathlib import Path
from datetime import date,timedelta
from flask import jsonify,request,abort,send_file

def install_waste(app,auth):
    def data():return json.loads(Path(__file__).with_name('waste_calendar.json').read_text())
    @app.get('/api/waste-calendar')
    @auth()
    def waste_calendar():return jsonify(data())
    @app.get('/api/waste-calendar/export')
    @auth()
    def waste_export():
        content=data();address=request.args.get('address','');schedules=[s for s in content['schedules'] if s['address']==address]
        if not schedules:abort(400)
        lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Hauskreis24//Amtlicher Abfallkalender//DE','X-WR-CALNAME:Abfall '+address]
        for schedule in schedules:
            for i,event in enumerate(schedule['events']):
                day=date.fromisoformat(event['date']);uid=f"{schedule['year']}-{i}-{address.replace(' ','-')}@hauskreis24"
                lines+=['BEGIN:VEVENT','UID:'+uid,'DTSTAMP:20261201T120000Z','DTSTART;VALUE=DATE:'+day.strftime('%Y%m%d'),'DTEND;VALUE=DATE:'+(day+timedelta(days=1)).strftime('%Y%m%d'),'SUMMARY:'+event['type'],'LOCATION:'+address+' Achim','DESCRIPTION:Quelle Landkreis Verden. Abruf '+content['checked']+'. Kurzfristige Änderungen in AbfallApp VER prüfen.','END:VEVENT']
        lines+=['END:VCALENDAR']
        return send_file(io.BytesIO(('\r\n'.join(lines)+'\r\n').encode()),mimetype='text/calendar',as_attachment=True,download_name='Abfallkalender-Achim.ics')
