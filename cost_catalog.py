"""Eindeutige Kostenarten-Zuordnung über wechselnde Bezeichnungen in den Vorlagen.
Keine Fuzzy-Zuordnung; unbekannte neue Positionen werden separat katalogisiert.
"""
import re,hashlib,unicodedata
from plan_archive import all_plans

def normalize(label):
    text=unicodedata.normalize('NFKD',label.casefold()).replace('ß','ss')
    return re.sub(r'[^a-z0-9]','',text)

# Schlüssel, Anzeigename, Gruppe, belegte Bezeichnungen
COSTS=[
 ('fiber','Glasfaseranschluss','Reparaturen & Investitionen',['Glasfaseranschluss']),
 ('rental_management','Mietverwaltung · Gesamtsumme','Verwaltung & Gebühren',['Mietverwaltung']),
 ('resident_outlays','Auslagen Bewohner · Gesamtsumme','Bewirtschaftung',['Auslagen Bewohner']),
 ('household_services','Haushaltsnahe · laut Vorlage','Verwaltung & Gebühren',['Haushaltsnahe']),
 ('cigarette_income','Erlöse Zigarettenautomat','Erträge',['Erlöse Zigarettenautomat']),
 ('caretaker','Hausmeister / Gartenpflege','Bewirtschaftung',['Hausmeister-/Gartenpflege','Hausmeister- und Gartenpflege']),
 ('cleaning','Hausreinigung','Bewirtschaftung',['Hausreinigung']),
 ('glass_cleaning','Glasreinigung','Bewirtschaftung',['Glasreinigung']),
 ('gutter_cleaning','Dachrinnenreinigung','Bewirtschaftung',['Dachrinnenreinigung']),
 ('winter','Winterdienst','Bewirtschaftung',['Winterdienst']),
 ('heat_water','Heiz- und Wasserkosten','Bewirtschaftung',['Heiz- und Wasserkosten']),
 ('rainwater','Niederschlagswasser','Bewirtschaftung',['Niederschlagswasser']),
 ('lighting','Beleuchtung / Allgemeinstrom','Bewirtschaftung',['Kosten der Beleuchtung','Beleuchtung']),
 ('waste','Müllgebühr Hausmeistertonne','Bewirtschaftung',['Müllgebühr Hausmeistertonne']),
 ('building_insurance','Gebäudeversicherung','Versicherungen & Abgaben',['Versicherung Gebäude','Gebäudeversicherung']),
 ('liability_insurance','Haftpflichtversicherung','Versicherungen & Abgaben',['Haftpflichtversicherung']),
 ('equipment_insurance','Geräteversicherung','Versicherungen & Abgaben',['Geräteversicherung']),
 ('dike','Deichgebühr','Versicherungen & Abgaben',['Deichgebühr']),
 ('repairs','Reparaturen · Konto 47500','Reparaturen & Investitionen',['Reparaturen','Reparaturen – Konto 47500']),
 ('doors','Austausch Haustüren','Reparaturen & Investitionen',['Austausch Haustüren']),
 ('reserve_repairs','Reparaturen aus Rücklage · Konto 30104','Reparaturen & Investitionen',['Reparaturen aus Rücklage']),
 ('sat','Sanierung SAT-Anlage','Reparaturen & Investitionen',['Sanierung SAT-Anlage']),
 ('windows_doors','Fenster- und Wohnungstürtausch','Reparaturen & Investitionen',['Fenster+Whg.türtausch','Fenster- und Wohnungstürtausch']),
 ('deductibles','Selbstbeteiligungen','Reparaturen & Investitionen',['Selbstbeteilung','Selbstbeteiligungen']),
 ('management','Verwaltervergütung','Verwaltung & Gebühren',['Verwaltervergütung']),
 ('legal_advice','Rechts- und Beratungskosten','Verwaltung & Gebühren',['Rechts-u.Beratungskosten','Rechts- und Beratungskosten']),
 ('utility_collection','Mahngebühren / Inkasso Versorger','Verwaltung & Gebühren',['Mahngeb.+Inkasso Versorger','Mahngebühren / Inkasso Versorger']),
 ('bank_fees','Nebenkosten Geldverkehr','Verwaltung & Gebühren',['Nebenkosten Geldverkehr']),
 ('smoke_alarm_rental','Rauchwarnmeldermiete','Verwaltung & Gebühren',['Rauchwarnmeldermiete']),
 ('returned_debit','Rücklastschriftgebühren','Verwaltung & Gebühren',['Rücklastschriftgebühren','Rücklastschriftgebühren – Gesamtsumme']),
 ('no_debit','Nichtteilnahme Lastschrift','Verwaltung & Gebühren',['Nichtteilnahme Lastschrift','Nichtteilnahme Lastschrift – Gesamtsumme']),
 ('reminders','Mahngebühren Eigentümer · Gesamtsumme','Verwaltung & Gebühren',['Mahngebühren','Mahngebühren – Gesamtsumme']),
 ('outlays','Auslagen · Gesamtsumme','Verwaltung & Gebühren',['Auslagen Eigentümer','Auslagen – Gesamtsumme']),
 ('labor_certificate','Lohnkostenausweis','Verwaltung & Gebühren',['Lohnkostenausweis','Lohnkostenausweis – Gesamtsumme']),
]
ALIASES={normalize(alias):key for key,label,group,aliases in COSTS for alias in aliases}

def category_key(label):return ALIASES.get(normalize(label),'source_'+hashlib.sha256(normalize(label).encode()).hexdigest()[:16])
def metric_key(category,kind):return ('heating' if category=='heat_water' else 'repairs' if category=='repairs' else 'cost_'+category) if kind=='actual' else 'plan_cost_'+category

def add_cost_metrics(metrics,general):
    categories={key:(label,group) for key,label,group,aliases in COSTS}
    if general:
        records=[general['annual']]+all_plans(general)+[x['annual'] for x in general.get('annual_archive',[])]
        for r in records:
            for e in r.get('entries',[]):categories.setdefault(category_key(e['label']),(e['label'],'Weitere Quellpositionen'))
    for cat,(label,group) in categories.items():
        for kind in ['actual','plan']:
            key=metric_key(cat,kind)
            if key in metrics:metrics[key].update(category=cat,group=group)
            else:metrics[key]={'label':label,'kind':kind,'field':None,'category':cat,'group':group}
    for key,label,kind,field in [
      ('income','Erträge · kostenmindernd laut Vorlage','actual','income_cents'),
      ('non_recoverable','Nicht zur Bewohnerumlage bestimmte Kosten','actual','non_recoverable_cents'),
      ('recoverable','Zur Bewohnerumlage bestimmte Kosten','actual','recoverable_cents'),
      ('reserve_contribution','Rücklagenzuführung laut Abrechnung','actual','reserve_contribution_cents'),
      ('reserve_withdrawal','Rücklagenentnahmen · gesamt','actual','reserve_withdrawal_cents'),
      ('reserve_closing','Rücklagen-Endstand · Spalte Bezahlt','actual','reserve_paid_closing_cents'),
      ('plan_non_recoverable','Geplante nicht zur Bewohnerumlage bestimmte Kosten','plan','non_recoverable_cents'),
      ('plan_recoverable','Geplante zur Bewohnerumlage bestimmte Kosten','plan','recoverable_cents')]:
        metrics[key]={'label':label,'kind':kind,'field':None,'aggregate_field':field,'group':'Summen & Rücklagen'}
    for d in metrics.values():d.setdefault('group','Summen & Rücklagen')
    return metrics

def source_category_value(record,category):
    rows=[e for e in record.get('entries',[]) if category_key(e['label'])==category]
    if not rows:return None,None
    return sum(e['cents'] for e in rows),' + '.join(e['label'] for e in rows)
