"""Bestehende Komponententests isolieren den separat in test_secure_access geprüften OTP-Layer.
Nur explizit aus lokalen Testdateien importiert, nie vom Server oder Docker geladen.
"""
def isolate_legacy_auth(app):
    for name,handler in app.extensions['legacy_auth'].items():app.view_functions[name]=handler
    app.extensions['access_check']=lambda c,u:True
