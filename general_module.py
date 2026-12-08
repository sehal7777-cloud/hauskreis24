"""Explizit freigegebene, bereinigte WEG-Gesamtzahlen. Keine Original-PDF-Auslieferung."""
import json,io,csv
from pathlib import Path
from flask import jsonify,send_file,abort,request
from plan_archive import get_plan
from cost_catalog import category_key,metric_key


def install_general(app,db,auth,audit,now,pdf_doc,data_dir):
    def load():
        file=data_dir/'weg_general.json'
        if not file.exists():file=Path(__file__).parent/'freigegebene_daten'/'weg_gesamt.json'
        if not file.exists():return None
        with file.open(encoding='utf-8') as f:data=json.load(f)
        # Supplement only missing years; existing local source records retain priority.
        extra=Path(__file__).parent/'freigegebene_daten'/'abrechnungen_2022_2023.json'
        if extra.exists() and data.get('data_kind')=='real_approved_aggregate' and data.get('unit_count')==72:
            supplement=json.loads(extra.read_text(encoding='utf-8'))
            existing={data['annual']['year']}|{r['annual']['year'] for r in data.get('annual_archive',[])}
            data.setdefault('annual_archive',[]).extend(r for r in supplement['annual_archive'] if r['annual']['year'] not in existing)
            data['annual_archive'].sort(key=lambda r:r['annual']['year'],reverse=True)
        for record in [data]+data.get('annual_archive',[]):
            for e in record.get('annual',{}).get('entries',[]):e['metric']=metric_key(category_key(e['label']),'actual')
        for record in [data]+data.get('plan_archive',[]):
            for e in record.get('plan',{}).get('entries',[]):e['metric']=metric_key(category_key(e['label']),'plan')
        return data

    def selected():
        d=load()
        if not d:abort(404)
        raw=request.args.get('year',str(d['annual']['year']))
        try:year=int(raw)
        except ValueError:abort(400,description='Ungültiges Jahr.')
        if year!=d['annual']['year']:
            record=next((x for x in d.get('annual_archive',[]) if x['annual']['year']==year),None)
            if not record:abort(404,description='Für dieses Jahr liegen keine freigegebenen Gesamtzahlen vor.')
            d={**d,**record,'sources':record['sources']+[x for x in d['sources'] if x['id']=='P']}
        try:plan_year=int(request.args.get('plan_year',str(d['plan']['year'])))
        except ValueError:abort(400,description='Ungültiges Planjahr.')
        plan=get_plan(d,plan_year)
        if plan is None:abort(404,description='Für dieses Jahr liegt kein Wirtschaftsplan vor.')
        if plan_year!=d['plan']['year']:
            record=next(x for x in d.get('plan_archive',[]) if x['plan']['year']==plan_year)
            d={**d,'plan':plan,'sources':[x for x in d['sources'] if x['id']!='P']+record.get('sources',[])}
        return d

    @app.get('/api/general/plan/report')
    @auth()
    def general_plan_report():
        d=load()
        if not d:abort(404)
        try:year=int(request.args.get('year',str(d['plan']['year'])))
        except ValueError:abort(400,description='Ungültiges Planjahr.')
        p=get_plan(d,year)
        if p is None:abort(404,description='Für dieses Jahr liegt kein Wirtschaftsplan vor.')
        euro=lambda c:f'{c/100:,.2f}'.replace(',','~').replace('.',',').replace('~','.')+' EUR'
        blocks=[('',f'Wirtschaftsplan {year} · ausschließlich WEG-Gesamtspalte · {d["unit_count"]} Einheiten'),('Abgrenzung',p['note']+' Keine persönlichen Vorschüsse, Einzelanteile, Originaldateien, Eigentümernamen oder Bankdaten.'),('Geplante Summen',f'Ausgaben: {euro(p["expenses_cents"])}\nRücklagenzuführung: {euro(p["reserve_contribution_cents"])}\nGesamtplan: {euro(p["total_cents"])}'),('Kostenpositionen','\n'.join(x['label']+': '+euro(x['cents']) for x in p['entries'])),('Kostenblöcke nach Vorlage',f'Zur Bewohnerumlage bestimmt: {euro(p["recoverable_cents"])}\nNicht zur Bewohnerumlage bestimmt: {euro(p["non_recoverable_cents"])}'),('Keine Doppelzählung','Die Kostenpositionen sind bereits in den Summen enthalten. Planung ist keine Ist-Ausgabe, keine Bankzahlung und kein Nachweis einer wirksamen Beschlussfassung. Rechtsfragen und Originalbelege gesondert prüfen.')]
        with db() as c:audit(c,'general_plan_report_export',str(year))
        return send_file(pdf_doc('Wirtschaftsplan '+str(year)+' · Gesamtübersicht',blocks),mimetype='application/pdf',as_attachment=True,download_name=f'WEG-Wirtschaftsplan-{year}-Gesamt.pdf')

    @app.get('/api/general/repairs.csv')
    @auth()
    def general_repairs_csv():
        data=selected();year=data['annual']['year']
        if data['repairs'].get('detail_available') is False:abort(409,description='Für dieses Jahr wurden keine Reparatur-Einzelbuchungen vorgelegt. Der Abrechnungs-Gesamtbetrag ist kein Buchungsexport.')
        out=io.StringIO();w=csv.writer(out,delimiter=';');w.writerow(['Interne Referenz (neu)','W-Datum laut Konto','Bereinigter Vorgang','Kategorie','Betrag EUR','Quellseite'])
        for r in data['repairs']['entries']:w.writerow([r['reference'],r['date'],r['title'],r['category'],f'{r["cents"]/100:.2f}'.replace('.',','),r['source_page']])
        with db() as c:audit(c,'general_repairs_export',f'Bereinigte Gesamtübersicht {year}')
        return send_file(io.BytesIO(('\ufeff'+out.getvalue()).encode('utf-8')),mimetype='text/csv',as_attachment=True,download_name=f'WEG-Reparaturen-{year}-bereinigt.csv')

    @app.get('/api/general/report')
    @auth()
    def general_report():
        d=selected();a=d['annual'];p=d['plan'];r=d['repairs'];year=a['year']
        euro=lambda c:f'{c/100:,.2f}'.replace(',','~').replace('.',',').replace('~','.')+' EUR'
        blocks=[('',f'Allgemeine Gesamtübersicht · {d["unit_count"]} Einheiten\nDokumentenauswertung: {d["review_date"]}\nExport: {now()} (UTC)'),('Datenschutz / Umfang',d['privacy']+' Keine persönlichen Abrechnungs- oder Plananteile, keine Originalunterlagen. Allgemeine Zahlen anhand hochgeladener Dokumente übernommen, nicht unabhängig belegt oder rechtlich geprüft.'),(f'Abrechnung {year} – Gesamtspalte',f'Kostenblöcke abzüglich Erträge: {euro(a["costs_cents"])}\nNicht zur Bewohnerumlage bestimmt laut Vorlage: {euro(a["non_recoverable_cents"])}\nZur Bewohnerumlage bestimmt laut Vorlage: {euro(a["recoverable_cents"])}\nErträge laut Vorlage (kostenmindernd): {euro(a.get("income_cents",0))}\nZuführung Rücklage: {euro(a["reserve_contribution_cents"])}\nAbzüglich Entnahmen: {euro(a["reserve_withdrawal_cents"])}\nNetto-Rücklagenbewegung: {euro(a["reserve_net_cents"])}\nAbrechnungssumme: {euro(a["statement_total_cents"])}'),('Keine Doppelzählung','Heiz-/Wasserkosten von '+euro(a['heat_water_cents'])+' und das Reparaturkonto von '+euro(r['total_cents'])+' sind in den Kostenblöcken enthalten und nicht zusätzlich zu addieren. Rücklagenentnahmen sind Finanzierung, keine weiteren Kosten.'),(f'Kostenpositionen {year}','\n'.join(f'{x["label"]}: {euro(x["cents"])}' for x in a['entries'])),('Rücklagenentwicklung – Spalte Bezahlt','\n'.join(f'{x["label"]}: {euro(x["cents"])}' for x in a['reserve_paid_entries'])+'\nEndstand: '+euro(a['reserve_paid_closing_cents'])+'\n'+a['reserve_note']),(f'Wirtschaftsplan {p["year"]}',f'Geplante Ausgaben: {euro(p["expenses_cents"])}\nGeplante Rücklagenzuführung: {euro(p["reserve_contribution_cents"])}\nGesamtplan: {euro(p["total_cents"])}\n'+p['note']),(f'Planpositionen {p["year"]}','\n'.join(f'{x["label"]}: {euro(x["cents"])}' for x in p['entries'])),(f'Reparaturen {year} – bereinigte Kontobuchungen',r['note']+'\n'+(str(r['count'])+' Buchungen' if r.get('detail_available',True) else 'Einzelbuchungen nicht vorgelegt')+' · Abrechnungsbetrag '+euro(r['total_cents']))]
        for row in r['entries']:blocks.append((row['reference']+' · '+row['date'],row['title']+'\nBetrag: '+euro(row['cents'])+' · Quellseite '+str(row['source_page'])))
        if d.get('reserve_repairs'):
            rr=d['reserve_repairs'];blocks.append(('Konto 30104 – Reparaturen aus Rücklage',rr['note']+'\nSumme: '+euro(rr['total_cents'])))
            for row in rr['entries']:blocks.append((row['reference']+' · '+row['date'],row['title']+'\nBetrag: '+euro(row['cents'])+' · Quellseite '+str(row['source_page'])))
        blocks.append(('Quellen / Abgrenzung','\n'.join(s['label']+' · Seiten '+s['pages'] for s in d['sources'])+'\nUmlagefähigkeit wird nur nach der Bezeichnung in der Vorlage wiedergegeben, nicht als rechtliche Feststellung. Es werden keine Aussagen über persönliche Schulden, Auszahlungen, aktuelle Bankstände oder wirksame Beschlüsse getroffen.'))
        with db() as c:audit(c,'general_report_export',f'Bereinigte Gesamtzahlen {year}')
        return send_file(pdf_doc('WEG-Finanzspiegel · Allgemeine Gesamtzahlen',blocks),mimetype='application/pdf',as_attachment=True,download_name=f'WEG-Gesamtspiegel-{year}-Plan-{p["year"]}.pdf')

    return load
