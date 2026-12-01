FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 hauskreis && mkdir -p /data && chown hauskreis:hauskreis /data
COPY --chown=hauskreis:hauskreis app.py document_control.py offline_access.py property_module.py general_module.py housing_module.py comparison_module.py plan_archive.py cost_catalog.py contacts_module.py secure_access.py evidence_module.py legal_module.py mail_worker.py preview_session.py manage.py deploy_check.py ./
COPY --chown=hauskreis:hauskreis templates ./templates
COPY --chown=hauskreis:hauskreis static ./static
COPY --chown=hauskreis:hauskreis freigegebene_daten/hausstruktur.json ./freigegebene_daten/hausstruktur.json
USER hauskreis
ENV DATA_DIR=/data APP_PREVIEW=0
EXPOSE 3000
CMD ["gunicorn","--bind","0.0.0.0:3000","--workers","1","--threads","4","--timeout","60","app:app"]
