"""Volume-Rechte beim Containerstart richten, dann dauerhaft zu UID/GID 10001 wechseln.
Kein Import der Flask-App vor Rechtewechsel, keine Ausgabe von Geheimnissen.
"""
import os
from pathlib import Path
import stat
import sys

APP_UID=10001
APP_GID=10001


def data_paths():
    raw=Path(os.environ.get('DATA_DIR','/data'))
    mount=Path(os.environ.get('RAILWAY_VOLUME_MOUNT_PATH','/data'))
    if not raw.is_absolute() or not mount.is_absolute():
        raise RuntimeError('DATA_DIR und Volume-Mount muessen absolute Pfade sein.')
    if raw.is_symlink() or mount.is_symlink():
        raise RuntimeError('Datenordner und Volume-Mount duerfen keine symbolischen Links sein.')
    target=raw.resolve();base=mount.resolve()
    if base in {Path('/'),Path('/app'),Path('/usr'),Path('/etc'),Path('/home'),Path('/var')}:
        raise RuntimeError('Unsicherer Volume-Mount: eigenen Datenordner verwenden.')
    if target!=base and base not in target.parents:
        raise RuntimeError('DATA_DIR muss innerhalb des Daten-Volumes liegen; Standard /data.')
    return target


def repair_data(target):
    target.mkdir(parents=True,exist_ok=True)
    def fix(path,directory):
        s=path.lstat()
        if stat.S_ISLNK(s.st_mode):
            raise RuntimeError('Symbolischer Link im Datenordner; bitte administrativ pruefen.')
        if not directory and (not stat.S_ISREG(s.st_mode) or s.st_nlink!=1):
            raise RuntimeError('Unerwarteter Dateityp/Hardlink im Datenordner; bitte pruefen.')
        if (s.st_uid,s.st_gid)!=(APP_UID,APP_GID):
            os.chown(path,APP_UID,APP_GID,follow_symlinks=False)
        mode=0o700 if directory else 0o600
        if stat.S_IMODE(s.st_mode)!=mode:os.chmod(path,mode,follow_symlinks=False)
    fix(target,True)
    # Keine Links verfolgen und keine fremden verschachtelten Mounts bearbeiten.
    for root,dirs,files in os.walk(target,followlinks=False):
        for name in dirs:
            p=Path(root)/name
            if p.is_symlink() or os.path.ismount(p):
                raise RuntimeError('Link oder weiterer Mount im Datenordner; bitte pruefen.')
            fix(p,True)
        for name in files:fix(Path(root)/name,False)


def main():
    if len(sys.argv)<2:raise RuntimeError('Kein Startbefehl fuer den Container angegeben.')
    target=data_paths()
    if os.geteuid()==0:
        repair_data(target)
        os.setgroups([])
        os.setgid(APP_GID)
        os.setuid(APP_UID)
        os.environ.update(HOME='/home/hauskreis',USER='hauskreis',LOGNAME='hauskreis')
    elif os.geteuid()!=APP_UID or not target.is_dir() or not os.access(target,os.W_OK|os.X_OK):
        raise RuntimeError('Datenordner nicht schreibbar. Container fuer die einmalige Rechtekorrektur als root starten; die App wechselt danach zu UID 10001.')
    os.umask(0o077)
    print('Containerstart: Datenrechte bereit; App laeuft mit UID '+str(os.geteuid())+'.',flush=True)
    os.execvp(sys.argv[1],sys.argv[1:])


if __name__=='__main__':
    try:main()
    except (OSError,RuntimeError) as e:
        print('Containerstart fehlgeschlagen: '+str(e),file=sys.stderr,flush=True)
        sys.exit(1)
