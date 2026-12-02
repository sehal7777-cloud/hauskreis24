"""Jahresarchiv und quellentreue Kostenvergleiche. Fehlend ist niemals null Euro."""
import json
from flask import request,jsonify,abort
from property_module import cents
from cost_catalog import add_cost_metrics,source_category_value
from plan_archive import all_plans,get_plan

METRICS={
 'annual_costs':{'label':'Abrechnungskosten / Lasten inkl. Netto-Rücklage','kind':'actual','field':'annual_costs_cents'},
 'operating_costs':{'label':'Kostenblöcke ohne Netto-Rücklagenbewegung','kind':'actual','field':None},
 'paid':{'label':'Reguläres Hausgeld · Ist laut Konto','kind':'actual','field':'advance_ist_cents'},
 'heating':{'label':'Enthaltene Heiz- / Wasserkosten','kind':'actual','field':'heating_included_cents'},
 'repairs':{'label':'Enthaltener Reparaturkostenanteil','kind':'actual','field':'repairs_included_cents'},
 'plan_total':{'label':'Gesamtplan inkl. Rücklagenzuführung','kind':'plan','field':None},
 'plan_expenses':{'label':'Geplante Ausgaben ohne Rücklagenzuführung','kind':'plan','field':None},
 'plan_reserve':{'label':'Geplante Rücklagenzuführung','kind':'plan','field':None},
}

def install_comparison(app,db,auth,audit,now,preview,general_loader):
    add_cost_metrics(METRICS,general_loader())
    with db() as c:c.executescript('''
CREATE TABLE IF NOT EXISTS property_years(year INTEGER PRIMARY KEY,created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS property_comparison_values(id INTEGER PRIMARY KEY,year INTEGER NOT NULL,scope TEXT NOT NULL,entity_id INTEGER NOT NULL DEFAULT 0,kind TEXT NOT NULL,metric TEXT NOT NULL,value_cents INTEGER NOT NULL,coverage_confirmed INTEGER NOT NULL DEFAULT 0,source_label TEXT NOT NULL,note TEXT NOT NULL DEFAULT '',updated TEXT NOT NULL,UNIQUE(year,scope,entity_id,kind,metric));
''')

    def sync_financials(c,uid,year,values,source,note):
        for metric,definition in METRICS.items():
            field=definition['field']
            if not field:continue
            if values.get(field) is None:
                c.execute("DELETE FROM property_comparison_values WHERE scope='unit' AND entity_id=? AND year=? AND kind='actual' AND metric=?",(uid,year,metric))
            else:
                c.execute("UPDATE property_comparison_values SET value_cents=?,source_label=?,note=?,updated=? WHERE scope='unit' AND entity_id=? AND year=? AND kind='actual' AND metric=?",(values[field],source,note,now(),uid,year,metric))
    app.extensions['sync_comparison_financials']=sync_financials

    def context(c,user,prop,documents,general):
        add_cost_metrics(METRICS,general)
        years={r[0] for r in c.execute('SELECT year FROM property_years')}
        actual=set();planned=set()
        for f in prop.get('financials',[]):actual.add(f['year'])
        actual.update(s['year'] for s in prop.get('statements',[]))
        actual.update(int(r['record_date'][:4]) for r in prop.get('records',[]))
        years.update(d['document_year'] for d in documents if d.get('document_year'))
        allowed={u['id'] for u in prop['units'] if u['kind']=='unit' and (user['role'] in ['admin','member'])}
        shared={(r['year'],r['kind'],r['metric']) for r in c.execute("SELECT * FROM pdf_import_sources WHERE scope='weg' AND shared_total=1")}
        values=[]
        for row in c.execute('SELECT * FROM property_comparison_values'):
            row=dict(row)
            if user['role']=='member' and row['scope']=='unit' and row['kind']=='plan' and not any(u['id']==row['entity_id'] and user['owner_id'] is not None and u['owner_id']==user['owner_id'] for u in prop['units']):continue
            if user['role'] not in ['admin','member'] and not((row['scope']=='unit' and row['entity_id'] in allowed) or (row['scope']=='weg' and (row['year'],row['kind'],row['metric']) in shared)):continue
            (actual if row['kind']=='actual' else planned).add(row['year']);values.append(row)
        if general:
            actual.add(general['annual']['year']);actual.update(x['annual']['year'] for x in general.get('annual_archive',[]));planned.update(p['year'] for p in all_plans(general))
        years.update(actual);years.update(planned)
        return {'years':[{'year':y,'has_actual':y in actual,'has_plan':y in planned} for y in sorted(years,reverse=True)],'metrics':METRICS,'values':values,'privacy':'Gemeinsame Kosten- und Wohnungsansicht; persönliche Wirtschaftspläne nur bei eigener Zuordnung.'}

    @app.post('/api/property/years')
    @auth('content')
    def add_year():
        j=request.get_json(silent=True) or {};year=j.get('year')
        if type(year)!=int or not 1900<=year<=2200:abort(400,description='Bitte ein Jahr zwischen 1900 und 2200 eingeben.')
        with db() as c:
            c.execute('INSERT OR IGNORE INTO property_years VALUES(?,?)',(year,now()));audit(c,'archive_year_added',str(year))
        return jsonify(ok=True,year=year)

    @app.post('/api/comparison/values')
    @auth('content')
    def save_value():
        if preview:abort(403,description='Echte Finanzwerte nur in einer geschützten Installation ergänzen.')
        add_cost_metrics(METRICS,general_loader())
        j=request.get_json(silent=True) or {};year=j.get('year');scope=j.get('scope');kind=j.get('kind');metric=j.get('metric');eid=j.get('entity_id',0)
        if type(year)!=int or not 1900<=year<=2200 or scope not in ['weg','building','unit'] or type(eid)!=int:abort(400,description='Jahr und Bereich prüfen.')
        if metric not in METRICS or METRICS[metric]['kind']!=kind:abort(400,description='Kennzahl und Abrechnung/Planung passen nicht zusammen.')
        source=j.get('source_label');note=j.get('note','')
        if not isinstance(source,str) or not source.strip() or len(source)>300 or not isinstance(note,str) or len(note)>5000:abort(400,description='Quelle und Hinweise angeben bzw. prüfen.')
        value=cents(j.get('value'),True)
        with db() as c:
            if scope=='weg':eid=0
            else:
                row=c.execute('SELECT kind FROM property_units WHERE id=?',(eid,)).fetchone()
                if not row or row['kind']!=('house' if scope=='building' else 'unit'):abort(400,description='Gebäude-/Wohnungsauswahl ungültig.')
                if scope=='unit' and kind=='plan' and request.user['role']=='member':
                    own=c.execute('SELECT owner_id FROM property_units WHERE id=?',(eid,)).fetchone()
                    if request.user['owner_id'] is None or own['owner_id']!=request.user['owner_id']:abort(403)
            c.execute('INSERT INTO property_comparison_values(year,scope,entity_id,kind,metric,value_cents,coverage_confirmed,source_label,note,updated) VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(year,scope,entity_id,kind,metric) DO UPDATE SET value_cents=excluded.value_cents,coverage_confirmed=excluded.coverage_confirmed,source_label=excluded.source_label,note=excluded.note,updated=excluded.updated',(year,scope,eid,kind,metric,value,int(j.get('coverage_confirmed') is True),source.strip(),note,now()))
            c.execute('DELETE FROM pdf_import_sources WHERE year=? AND scope=? AND entity_id=? AND kind=? AND metric=?',(year,scope,eid,kind,metric))
            # Persönliche Ist-Kennzahlen erscheinen konsistent auch in der Wohnungsakte.
            if scope=='unit' and kind=='actual' and METRICS[metric]['field']:
                old=c.execute('SELECT values_json,source_label,note FROM property_financials WHERE unit_id=? AND year=?',(eid,year)).fetchone()
                values=json.loads(old['values_json']) if old else {}
                values[METRICS[metric]['field']]=value
                detail=(old['note']+'\n' if old else '')+METRICS[metric]['label']+': '+source.strip()+'. '+note+(' Abdeckung nicht bestätigt; Teilbetrag.' if j.get('coverage_confirmed') is not True else '')
                label=source.strip() if not old else 'Mehrere dokumentierte Quellen; siehe Hinweise'
                c.execute('INSERT INTO property_financials(unit_id,year,values_json,source_label,note,updated) VALUES(?,?,?,?,?,?) ON CONFLICT(unit_id,year) DO UPDATE SET values_json=excluded.values_json,source_label=excluded.source_label,note=excluded.note,updated=excluded.updated',(eid,year,json.dumps(values),label,detail[-5000:],now()))
            c.execute('INSERT OR IGNORE INTO property_years VALUES(?,?)',(year,now()));audit(c,'comparison_value_saved',f'{year}; {kind}; {scope} {eid}; {metric}')
        return jsonify(ok=True)

    @app.get('/api/comparison')
    @auth()
    def comparison():
        general=general_loader();add_cost_metrics(METRICS,general)
        user=request.user;isadmin=user['role'] in ['admin','member'];view=request.args.get('view','years');scope=request.args.get('scope','weg');kind=request.args.get('kind','actual');metric=request.args.get('metric','annual_costs');rawyear=request.args.get('year','all')
        if view not in ['years','buildings','units'] or scope not in ['weg','building','unit'] or metric not in METRICS or METRICS[metric]['kind']!=kind:abort(400,description='Ungültiger Vergleichsbereich oder Kennzahl.')
        try:
            year=None if rawyear=='all' else int(rawyear);eid=int(request.args.get('entity_id','0'));building=int(request.args.get('building_id','0'))
            if year is not None and not 1900<=year<=2200:raise ValueError()
        except ValueError:abort(400,description='Ungültiges Jahr oder Objekt.')
        general=general_loader()
        with db() as c:
            allunits=[dict(r) for r in c.execute('SELECT * FROM property_units')];units={u['id']:u for u in allunits if u['kind']=='unit'};houses={u['id']:u for u in allunits if u['kind']=='house'}
            permitted={uid:u for uid,u in units.items() if (isadmin and (kind!='plan' or user['role']=='admin' or (user['owner_id'] is not None and u['owner_id']==user['owner_id']))) or (user['owner_id'] is not None and u['owner_id']==user['owner_id'])}
            visible_houses={hid:h for hid,h in houses.items() if isadmin or any(u['parent_id']==hid for u in permitted.values())}
            if (scope=='unit' and eid not in permitted) or (scope=='building' and eid not in visible_houses) or (building and building not in visible_houses):abort(403)
            finances={}
            for r in c.execute('SELECT * FROM property_financials'):
                if r['unit_id'] in permitted:finances[(r['unit_id'],r['year'])]={'values':json.loads(r['values_json']),'source':r['source_label']}
            legacy={}
            for r in c.execute('SELECT * FROM property_statements'):
                if r['unit_id'] in permitted:legacy[(r['unit_id'],r['year'])]=r['costs_cents']
            shared={(r['year'],r['kind'],r['metric']) for r in c.execute("SELECT * FROM pdf_import_sources WHERE scope='weg' AND shared_total=1")}
            custom={}
            for r in c.execute('SELECT * FROM property_comparison_values'):
                r=dict(r)
                if user['role']=='member' and r['scope']=='unit' and r['kind']=='plan' and r['entity_id'] not in permitted:continue
                if not isadmin and not((r['scope']=='unit' and r['entity_id'] in permitted) or (r['scope']=='weg' and (r['year'],r['kind'],r['metric']) in shared)):continue
                custom[(r['scope'],r['entity_id'],r['year'],r['kind'],r['metric'])]=r
            registered={r[0] for r in c.execute('SELECT year FROM property_years')}
        data_years={y for uid,y in finances} if kind=='actual' else set()
        if kind=='actual':data_years.update(y for uid,y in legacy)
        data_years.update(k[2] for k in custom if k[3]==kind)
        if general:
            data_years.add(general['annual' if kind=='actual' else 'plan']['year'])
            if kind=='actual':data_years.update(x['annual']['year'] for x in general.get('annual_archive',[]))
            else:data_years.update(p['year'] for p in all_plans(general))
        active_years=[year] if year is not None else sorted(data_years)
        # Eine vollständige Zeile ist nur bei dokumentiertem Betrag und vollständigem Bereich darstellbar.
        def known(value,source,covered=1,expected=1,complete=True,note=''):
            return {'value_cents':value if complete else None,'known_subtotal_cents':value,'covered_units':covered,'expected_units':expected,'complete':complete,'source':source,'note':note}
        def missing(expected=1,note='Kein belegter Wert hinterlegt.'):
            return {'value_cents':None,'known_subtotal_cents':None,'covered_units':0,'expected_units':expected,'complete':False,'source':'','note':note}
        def one(which,ident,y):
            row=custom.get((which,ident,y,kind,metric))
            if row:
                count=1 if which=='unit' else len([u for u in units.values() if which=='weg' or u['parent_id']==ident])
                count=max(count,1);complete=bool(row['coverage_confirmed'])
                return known(row['value_cents'],row['source_label'],count if complete else 0,count,complete,row['note'] or ('Abdeckung nicht bestätigt.' if not complete else 'Manuell dokumentierter Bereichswert; nicht unabhängig geprüft.'))
            if which=='unit':
                f=finances.get((ident,y));field=METRICS[metric]['field']
                if kind=='actual' and f and field and f['values'].get(field) is not None:return known(f['values'][field],f['source'],note='Kontowerte laut Dokument, kein unabhängiger Banknachweis.')
                if kind=='actual' and metric=='annual_costs' and (ident,y) in legacy:return known(legacy[(ident,y)],'Manuell erfasste Jahreswerte',note='Nur so belastbar wie der erfasste Ausgangswert.')
                return missing()
            if which=='weg' and general:
                archive=next((x for x in general.get('annual_archive',[]) if x['annual']['year']==y),None)
                actual_data=general if y==general['annual']['year'] else archive
                if kind=='actual' and actual_data:
                    a=actual_data['annual'];definition=METRICS[metric]
                    if definition.get('category'):
                        value,label=source_category_value(a,definition['category'])
                        if value is not None:return known(value,'Abrechnung '+str(y)+' · Gesamtspalte · '+label,general['unit_count'],general['unit_count'],note='Enthaltene Kostenposition; nicht zusätzlich zur Abrechnungssumme addieren. Bezeichnungen über explizite Kostenarten-Zuordnung vereinheitlicht.')
                    if definition.get('aggregate_field') and a.get(definition['aggregate_field']) is not None:return known(a[definition['aggregate_field']],'Abrechnung '+str(y)+' · Gesamtspalte',general['unit_count'],general['unit_count'],note='Quellwert der ausgewählten Summe; Rücklagenbewegungen und Endbestand nicht als zusätzliche Betriebskosten addieren. Kein Banknachweis.')
                    v={'annual_costs':a['statement_total_cents'],'operating_costs':a['costs_cents'],'heating':a['heat_water_cents'],'repairs':actual_data['repairs']['total_cents']}.get(metric)
                    if v is not None:return known(v,'Freigegebene Gesamtspalte der Abrechnung '+str(y),general['unit_count'],general['unit_count'],note='WEG-Gesamtbetrag, nicht aus Wohnungswerten hochgerechnet.')
                p=get_plan(general,y) if kind=='plan' else None
                if p is not None:
                    definition=METRICS[metric]
                    if definition.get('category'):
                        value,label=source_category_value(p,definition['category'])
                        if value is not None:return known(value,'Wirtschaftsplan '+str(y)+' · Gesamtspalte · '+label,general['unit_count'],general['unit_count'],note='Dokumentierte Planposition, keine Ist-Ausgabe oder Zahlung. Fehlende Planposition ist kein Nullwert.')
                    if definition.get('aggregate_field') and p.get(definition['aggregate_field']) is not None:return known(p[definition['aggregate_field']],'Wirtschaftsplan '+str(y)+' · Gesamtspalte',general['unit_count'],general['unit_count'],note='Dokumentierte Plansumme, keine Ist-Ausgabe oder Zahlung.')
                    v={'plan_total':p['total_cents'],'plan_expenses':p['expenses_cents'],'plan_reserve':p['reserve_contribution_cents']}.get(metric)
                    if v is not None:return known(v,'Freigegebene Gesamtspalte Wirtschaftsplan '+str(y),general['unit_count'],general['unit_count'],note='Planwert; kein Ist-Aufwand oder Nachweis wirksamer Beschlussfassung.')
            members=[u for u in units.values() if which=='weg' or u['parent_id']==ident];parts=[one('unit',u['id'],y) if u['id'] in permitted else missing() for u in members]
            if not parts:return missing(max(len(members),1))
            covered=sum(x['complete'] for x in parts);subtotal=sum(x['known_subtotal_cents'] or 0 for x in parts) if any(x['known_subtotal_cents'] is not None for x in parts) else None
            return known(subtotal,'Summe dokumentierter Einzelwerte',covered,len(parts),covered==len(parts),'Keine Verteilung nach Wohnungszahl; fehlende oder nicht freigegebene Einzelwerte verhindern eine vollständige Bereichssumme.') if subtotal is not None else missing(len(parts))
        def across(which,ident,years):
            if not years:return missing()
            parts=[one(which,ident,y) for y in years]
            if len(parts)==1:return parts[0]
            complete=all(x['complete'] for x in parts);subtotal=sum(x['known_subtotal_cents'] or 0 for x in parts) if any(x['known_subtotal_cents'] is not None for x in parts) else None
            return {'value_cents':sum(x['value_cents'] for x in parts) if complete else None,'known_subtotal_cents':subtotal,'covered_units':sum(x['covered_units'] for x in parts),'expected_units':sum(x['expected_units'] for x in parts),'complete':complete,'source':'Mehrjahressumme: '+', '.join(map(str,years)),'note':'Abdeckung zählt Wohnungs-Jahre. Keine Summierung von Ist und Plan oder von enthaltenen Teilkosten mit Gesamtkosten.'}
        rows=[]
        if view=='years':
            years=sorted(registered|data_years|(({general['annual']['year']}|{p['year'] for p in all_plans(general)}) if general else set())) if year is None else [year]
            for y in years:rows.append({'id':y,'label':str(y),'year':y,**one(scope,eid,y)})
        elif view=='buildings':
            for hid,h in sorted(visible_houses.items(),key=lambda t:(t[1]['house'].startswith('Friedrich'),len(t[1]['house']),t[1]['house'])):
                rows.append({'id':hid,'label':h['house'],**across('building',hid,active_years)})
        else:
            for uid,u in sorted(permitted.items(),key=lambda t:(t[1]['unit_number'] is None,t[1]['unit_number'] or 0,t[1]['code'])):
                if building and u['parent_id']!=building:continue
                rows.append({'id':uid,'label':u['code'],'building':u['house'],**across('unit',uid,active_years)})
        complete=[r for r in rows if r['complete'] and r['value_cents'] is not None]
        changes=None
        if view=='years' and len(complete)>=2:
            first,last=complete[0],complete[-1];changes={'from':first['label'],'to':last['label'],'delta_cents':last['value_cents']-first['value_cents'],'percent':None if first['value_cents']==0 else round((last['value_cents']-first['value_cents'])/first['value_cents']*100,2)}
        return jsonify(view=view,scope=scope,kind=kind,metric=metric,metric_label=METRICS[metric]['label'],year=year,period_years=active_years,rows=rows,complete_rows=len(complete),total_rows=len(rows),change=changes,warning='Nur vollständig dokumentierte Werte werden als Datenpunkte oder Säulen verglichen. Teilbeträge stehen separat in der Tabelle. Keine Preis-/Flächenbereinigung; unterschiedliche Kostenstruktur oder Zeiträume prüfen. Ist und Planung bleiben getrennt.')
    return context
