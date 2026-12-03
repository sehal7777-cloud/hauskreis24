"""Tests absichtlich in getrennten Prozessen: jede Suite verwendet eigene App-Konfiguration."""
import subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SUITES=['test_app.py','test_property.py','test_general.py','test_contacts.py','test_housing.py','test_comparison.py','test_secure_access.py','test_evidence.py','test_upload_access.py','test_mail_transport.py','test_pdf_import.py','test_deployment_data.py','test_hierarchy_repair.py','test_conversation.py','test_invoice_portal.py','test_management_setup.py','test_premium_refinement.py','test_mailboxes.py','test_header.py','test_access_csv.py','test_personal_plans.py','test_owner_structure.py','test_owner_polls.py','test_owner_content.py','test_portal_mail.py','test_mail_setup.py']
for suite in SUITES:
    print('\n=== '+suite+' ===',flush=True)
    result=subprocess.run([sys.executable,suite],cwd=ROOT)
    if result.returncode:raise SystemExit(result.returncode)
print('\nAlle Testsuiten erfolgreich. Keine echten Konten/E-Mails verwendet.')
