"""Prüft Git-Index (wenn gestaged), sonst Repository-Dateien. Kein Ersatz für Secret-Scanning.
Prüft auch die freigegebenen JSON-Datensätze; gibt niemals gefundene Geheimnisse aus.
"""
import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def git_run(args):
    try:return subprocess.run(['git']+args,cwd=ROOT,capture_output=True)
    except FileNotFoundError:return subprocess.CompletedProcess(['git']+args,127,b'',b'')
ALLOWED_ENV={'.env.example','.env.production.example'}
BLOCKED_DIRS={'data','private-data','preview-data','uploads','private_eigentuemer','auswertung_2024','backups','artifacts'}
SKIP_DIRS={'.git','.venv','venv','__pycache__','node_modules','.pytest_cache','.cache'}
def candidates():
    r=git_run(['ls-files','-z'])
    if r.returncode==0 and r.stdout:return [Path(p.decode()) for p in r.stdout.split(b'\0') if p]
    return [p.relative_to(ROOT) for p in ROOT.rglob('*') if p.is_file() and not set(p.relative_to(ROOT).parts)&(SKIP_DIRS|BLOCKED_DIRS)]
errors=[]
indexed=git_run(['ls-files','-z'])
USE_INDEX=indexed.returncode==0 and bool(indexed.stdout)
def content(rel):
    if USE_INDEX:
        r=git_run(['show',':'+rel.as_posix()])
        if r.returncode:raise RuntimeError('Git-Index nicht lesbar: '+str(rel))
        return r.stdout
    return (ROOT/rel).read_bytes()
for rel in candidates():
    p=ROOT/rel
    if not USE_INDEX and not p.exists():continue
    if p.is_symlink():errors.append(f'{rel}: symbolische Links nicht im Freigabepaket erlaubt');continue
    parts=set(rel.parts)
    if parts&BLOCKED_DIRS or rel.name=='private_documents.json':errors.append(f'{rel}: privater/Laufzeitpfad');continue
    if (rel.name.startswith('.env') and rel.name not in ALLOWED_ENV) or p.suffix.lower() in {'.sqlite','.sqlite3','.db','.zip','.pdf','.pem','.key','.p12','.pfx'} or '.sqlite-' in rel.name:errors.append(f'{rel}: Datenbank, Originaldatei, Paket oder Geheimnisdatei');continue
    raw=content(rel)
    if len(raw)>10*1024*1024:errors.append(f'{rel}: unerwartet große Datei')
    if p.suffix in {'.py','.js','.json','.md','.txt','.yaml','.yml','.html'} or rel.name in ALLOWED_ENV:
        text=raw.decode(errors='replace')
        for pattern in [r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'\bgh[pousr]_[A-Za-z0-9]{30,}\b',r'\bgithub_pat_[A-Za-z0-9_]{30,}\b',r'\bDE\d{20}\b',r'\bre_[A-Za-z0-9]{24,}\b']:
            if re.search(pattern,text):errors.append(f'{rel}: mögliches Geheimnis oder Bankdatum (Inhalt unterdrückt)')
    if rel.name in ALLOWED_ENV:
        for line in raw.decode(errors='replace').splitlines():
            if '=' not in line or line.lstrip().startswith('#'):continue
            key,value=line.split('=',1)
            if key.strip() in {'SECRET_KEY','SMTP_PASSWORD','SMTP_USER','MAIL_FROM','RESEND_API_KEY'} and value.strip():errors.append(f'{rel}: Geheimnis-/Kontofeld in Vorlage nicht leer')
# Freigegebene Quellen dürfen keine Eigentümer-/Kontaktdaten oder Einzelwerte enthalten.
def inspect_json(value,path):
    if isinstance(value,dict):
        for k,v in value.items():
            if k.lower() in {'owner','owner_id','owner_name','email','iban','bic','own_share','own_share_cents','monthly','monthly_cents','user_id','phone'}:errors.append(f'{path}: personenbezogenes/individuelles Feld {k}')
            inspect_json(v,path)
    elif isinstance(value,list):
        for v in value:inspect_json(v,path)
for rel in candidates():
    if rel.parent==Path('freigegebene_daten') and rel.suffix=='.json':inspect_json(json.loads(content(rel)),rel)
if errors:
    print('REPOSITORY-PRÜFUNG FEHLGESCHLAGEN:');print('\n'.join(errors));sys.exit(1)
print('Repository-Prüfung OK: keine gesperrten Dateien oder erkannten Geheimnisse; freigegebene JSON-Felder geprüft. Manuelle Prüfung bleibt erforderlich.')
