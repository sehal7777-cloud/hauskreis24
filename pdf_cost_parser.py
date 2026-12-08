"""Strenger Kostenparser fuer textbasierte Hausgeldabrechnungen/Wirtschaftsplaene.
Nur erkannte Kostenzeilen; keine Namen, Bankdaten oder Rohtexte im Ergebnis.
Unbekanntes Layout oder Summenfehler verhindert die Uebernahme. Kein OCR.
"""
import re,json,sys
from pathlib import Path
from cost_catalog import COSTS,category_key,metric_key,normalize

MONEY=re.compile(r'(?<![\d.,])(-?\s*(?:\d{1,3}(?:\.\d{3})*|\d+),\d{2})\s*(?:EUR\b|€)')
CATS={key:label for key,label,group,aliases in COSTS}
ALIASES=sorted([(normalize(a),key) for key,label,group,aliases in COSTS for a in aliases],reverse=True,key=lambda x:len(x[0]))
def euros(raw):return int(raw.replace(' ','').replace('.','').replace(',',''))

def parse_pages(pages):
    result={'ready':False,'year':None,'kind':None,'unit_number':None,'rows':[],'errors':[],'warnings':['Plan ist keine Zahlung. Enthaltene Kosten und Ruecklagen nicht doppelt addieren. Nur die ersten beiden PDF-Seiten werden fuer dieses Layout ausgewertet.']}
    text='\n'.join(pages)
    kind='plan' if re.search(r'Wirtschaftsplan\s+f[üu]r\s+das\s+Wirtschaftsjahr',text,re.I) else 'actual' if re.search(r'Hausgeldabrechnung',text,re.I) else None
    result['kind']=kind
    year_pat=r'Wirtschaftsplan\s+f[üu]r\s+das\s+Wirtschaftsjahr\s+01\.01\.(\d{4})\s+bis\s+31\.12\.\1' if kind=='plan' else r'(?<!Ihr )Abrechnungszeitraum\s+01\.01\.(\d{4})\s+bis\s+31\.12\.\1'
    years=set(re.findall(year_pat,text,re.I))
    if kind is None or len(years)!=1 or not ('Ihr Anteil' in text and 'Gesamt' in text and re.search('Abrechnungspos(?:ten|ition)',text,re.I)):
        result['errors'].append('Kein eindeutig unterstuetztes Abrechnungs-/Planlayout mit Gesamt- und Anteilsspalte und vollem Kalenderjahr erkannt. Heizkosten-Einzelabrechnungen, Eigentuemerlisten und Buchungslisten sind keine zweite WEG-Jahresabrechnung.');return result
    year=int(next(iter(years)))
    if not 1900<=year<=2200:result['errors'].append('Jahr ausserhalb des unterstuetzten Bereichs.');return result
    result['year']=year
    units=set(map(int,re.findall(r'Wohnung\s+(\d{1,3})\b',text)))
    if len(units)==1:result['unit_number']=next(iter(units))
    group=None;entries={};aggregates={};subtotals={};reserve=None;total=None;ended=False
    def unique(store,key,pair,page):
        value={'total':pair[0],'share':pair[1],'page':page}
        if key in store and store[key]!=value:result['errors'].append('Mehrdeutige oder doppelte Summen/Kostenposition erkannt.')
        else:store[key]=value
    for page_num,page in enumerate(pages,1):
        for line in page.splitlines():
            compact=normalize(re.sub(r'^\s*\d[\d.,]*\s{2,}', '', line));amounts=[euros(m.group(1)) for m in MONEY.finditer(line)]
            if compact.startswith('2entwicklungdererhaltungsrucklagen') or compact.startswith('entwicklungdererhaltungsrucklagen'):ended=True
            if ended:continue
            if 'nichtzurumlage' in compact and ('kosten' in compact):group='non_recoverable'
            elif compact.startswith('zurumlageaufbewohnerbestimmtekosten') or compact=='umlagebewohner':group='recoverable'
            elif compact=='ertrage' and kind=='actual':group='income'
            elif compact=='rucklagen' and kind=='plan':group='reserve'
            if compact.startswith('erhaltungsrucklage'):group='reserve'
            if len(amounts)==2 and group in ['non_recoverable','recoverable','income']:
                parts=re.split(r'\s{2,}',line.strip());label=parts[1] if re.match(r'^\d',parts[0]) and len(parts)>1 else parts[0]
                cat=category_key(label)
                if cat in CATS:
                    if cat in entries:result['errors'].append('Kostenposition doppelt erkannt; keine automatische Addition.');continue
                    entries[cat]={'metric':metric_key(cat,kind),'label':CATS[cat],'group':group,'total':amounts[0],'share':amounts[1],'page':page_num}
                elif re.search(r'[A-Za-zÄÖÜäöüß]',label) and not compact.startswith(('zwischensumme','erhaltungsrucklage','zufuhrung','entnahmen','abrechnungssumme','abzgl','summ','rucklagen')):
                    result['errors'].append('Unbekannte Betragszeile im Kostenblock; fachliche Pruefung erforderlich.')
            if len(amounts)==2:
                if compact.startswith('zwischensummenichtumlagefahigekosten'):unique(subtotals,'non_recoverable',amounts,page_num)
                elif compact.startswith('zwischensummeumlagefahigekosten'):unique(subtotals,'recoverable',amounts,page_num)
                elif compact.startswith('zwischensummeertrage'):unique(subtotals,'income',amounts,page_num)
                elif kind=='actual' and compact.startswith('zufuhrungltwirtschaftsplan'):unique(aggregates,'reserve_contribution',amounts,page_num)
                elif kind=='actual' and compact.startswith('entnahmen'):unique(aggregates,'reserve_withdrawal',[abs(v) for v in amounts],page_num)
                elif kind=='actual' and compact.startswith('abrechnungssumme'):unique(aggregates,'annual_costs',amounts,page_num)
                elif kind=='plan' and compact.startswith('rucklagen') and len(re.split(r'\s{2,}',line.strip()))>2:unique(aggregates,'plan_reserve',amounts,page_num)
            if kind=='plan' and len(amounts)==1:
                if compact.startswith('gesamtausgabenwegsonstigeeinnahmenzufuhrungenerhaltungsrucklagen'):
                    unique(aggregates,'plan_total', [amounts[0],None],page_num)
                elif compact.startswith('summeausgabensonstigeeinnahmenrucklagenihranteil'):
                    if 'plan_total' in aggregates:aggregates['plan_total']['share']=amounts[0]
    if len(entries)<3:result['errors'].append('Zu wenige sicher erkannte Kostenpositionen.')
    for group_name,metric in [('non_recoverable','non_recoverable'),('recoverable','recoverable'),('income','income')]:
        members=[e for e in entries.values() if e['group']==group_name]
        if group_name=='income' and not members and 'income' not in subtotals:continue
        pair=[sum(e[col] for e in members) for col in ['total','share']]
        if not members:result['errors'].append('Ein Kostenblock fehlt.')
        if kind=='actual' and (group_name not in subtotals or any(pair[i]!=subtotals[group_name][col] for i,col in enumerate(['total','share']))):
            result['errors'].append('Kostenblock stimmt nicht mit ausgewiesener Zwischensumme ueberein.')
        aggregates['plan_'+metric if kind=='plan' else metric]={'total':pair[0],'share':pair[1],'page':None}
    expenses={col:sum(e[col] for e in entries.values()) for col in ['total','share']}
    aggregates['plan_expenses' if kind=='plan' else 'operating_costs']={**expenses,'page':None}
    required=['plan_total','plan_reserve'] if kind=='plan' else ['annual_costs','reserve_contribution','reserve_withdrawal']
    if any(k not in aggregates for k in required):result['errors'].append('Gesamt- oder Ruecklagensumme fehlt; keine Uebernahme.')
    else:
        for col in ['total','share']:
            calculated=expenses[col]+aggregates['plan_reserve' if kind=='plan' else 'reserve_contribution'][col]
            if kind=='actual':calculated-=aggregates['reserve_withdrawal'][col]
            stated=aggregates['plan_total' if kind=='plan' else 'annual_costs'][col]
            if stated is None or calculated!=stated:result['errors'].append('Ausgaben plus/minus Ruecklage stimmen nicht mit der ausgewiesenen Gesamt-/Anteilsumme ueberein.')
    aggregate_labels={'income':'Erträge · kostenmindernd laut Vorlage','annual_costs':'Abrechnungssumme inkl. Netto-Ruecklage','operating_costs':'Kosten ohne Netto-Ruecklage','non_recoverable':'Nicht zur Bewohnerumlage bestimmte Kosten','recoverable':'Zur Bewohnerumlage bestimmte Kosten','reserve_contribution':'Ruecklagenzufuehrung','reserve_withdrawal':'Ruecklagenentnahmen','plan_total':'Gesamtplan inkl. Ruecklage','plan_expenses':'Geplante Ausgaben ohne Ruecklage','plan_reserve':'Geplante Ruecklagenzufuehrung','plan_non_recoverable':'Geplante nicht zur Bewohnerumlage bestimmte Kosten','plan_recoverable':'Geplante zur Bewohnerumlage bestimmte Kosten'}
    result['rows']=list(entries.values())+[{'metric':key,'label':aggregate_labels[key],'group':'aggregate',**value} for key,value in aggregates.items()]
    result['errors']=list(dict.fromkeys(result['errors']));result['ready']=not result['errors'];return result


def parse_pdf(path):
    from pypdf import PdfReader
    reader=PdfReader(path)
    if reader.is_encrypted:raise ValueError('Verschluesselte PDFs werden nicht automatisch importiert.')
    if not 1<=len(reader.pages)<=40:raise ValueError('PDF-Seitenzahl ausserhalb des Importlimits (1 bis 40).')
    return parse_pages([(p.extract_text(extraction_mode='layout') or '') for p in reader.pages[:2]])


if __name__=='__main__':
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(512*1024*1024,512*1024*1024))
        result=parse_pdf(sys.argv[1])
    except Exception:result={'ready':False,'rows':[],'errors':['PDF nicht sicher auswertbar. Verschluesselung, Scan oder unbekanntes Layout moeglich. Kein automatisches OCR und keine erfundenen Zahlen.']}
    print(json.dumps(result,ensure_ascii=True))
