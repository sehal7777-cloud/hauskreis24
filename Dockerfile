FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && groupadd -g 10001 hauskreis && useradd -m -u 10001 -g 10001 hauskreis && mkdir -p /data && chown hauskreis:hauskreis /data
COPY --chown=hauskreis:hauskreis app.py notice_module.py mailbox_module.py portal_mail_transport.py personal_mail_transport.py header_module.py access_csv_module.py personal_plan_module.py premium_refinement.py waste_module.py waste_calendar.json invoice_portal.py pdf_cost_parser.py pdf_import_module.py mail_transport.py document_control.py offline_access.py property_module.py general_module.py housing_module.py comparison_module.py plan_archive.py cost_catalog.py contacts_module.py secure_access.py evidence_module.py legal_module.py mail_worker.py preview_session.py manage.py deploy_check.py ./
COPY container_start.py ./
RUN chown root:root /app/container_start.py && chmod 644 /app/container_start.py
COPY --chown=hauskreis:hauskreis templates ./templates
COPY --chown=hauskreis:hauskreis static ./static
COPY --chown=hauskreis:hauskreis freigegebene_daten ./freigegebene_daten
# Nur der Entrypoint beginnt als root. Vor App-Import wechselt er fest zu UID/GID 10001.
USER root
ENV DATA_DIR=/data APP_PREVIEW=0
EXPOSE 3000
ENTRYPOINT ["python","/app/container_start.py"]
CMD ["gunicorn","--bind","0.0.0.0:3000","--workers","1","--threads","4","--timeout","60","--no-control-socket","app:app"]
