"""Cookie-unabhängiger Sitzungstransport ausschließlich für die öffentliche Testvorschau.
Signierte kurzlebige Sitzungen im Request-/Response-Header, niemals in URLs.
Produktive Sitzungs- und CSRF-Regeln werden nicht gelockert.
"""
from flask.sessions import SecureCookieSessionInterface
from itsdangerous import BadSignature

HEADER='X-Hauskreis-Preview-Session'

class PreviewSessionInterface(SecureCookieSessionInterface):
    def open_session(self,app,request):
        token=request.headers.get(HEADER)
        if token:
            serializer=self.get_signing_serializer(app)
            try:
                data=serializer.loads(token,max_age=int(app.permanent_session_lifetime.total_seconds()))
                return self.session_class(data)
            except BadSignature:
                return self.session_class()
        return super().open_session(app,request)

    def save_session(self,app,session,response):
        # Memory-only browser transport also works when the iframe blocks cookies/storage.
        serializer=self.get_signing_serializer(app)
        response.headers[HEADER]=serializer.dumps(dict(session)) if session else ''
        response.headers.add('Vary',HEADER)
        super().save_session(app,session,response)
