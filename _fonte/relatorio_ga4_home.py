"""Consulta exclusivamente visualizações agregadas de páginas do Serras & Formas.

Sem credenciais ou sem amostra válida, o destaque 'Mais lidos' não é publicado.
O resultado bruto fica na árvore de build excluída do FTP (_fonte).
"""
import datetime as dt
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

def main():
    dest = Path(__file__).resolve().parent / "mais_lidos.json"
    dest.unlink(missing_ok=True)
    prop = os.environ.get("SF_GA4_PROPERTY_ID", "").strip()
    credentials = os.environ.get("SF_GA4_READER_JSON", "")
    if not prop.isdecimal() or not credentials:
        print("GA4: integração de leitura ainda não configurada; sem ranking público.")
        return
    try:
        from google.analytics.data_v1beta import BetaAnalyticsDataClient
        from google.analytics.data_v1beta.types import (
            DateRange, Dimension, Filter, FilterExpression, FilterExpressionList, Metric, RunReportRequest,
        )
        from google.oauth2.service_account import Credentials
        creds = Credentials.from_service_account_info(json.loads(credentials),
                    scopes=["https://www.googleapis.com/auth/analytics.readonly"])
        client = BetaAnalyticsDataClient(credentials=creds)
        finish = dt.datetime.now(ZoneInfo("America/Sao_Paulo")).date() - dt.timedelta(days=1)
        start = finish - dt.timedelta(days=29)
        request = RunReportRequest(
            property=f"properties/{prop}",
            date_ranges=[DateRange(start_date=str(start), end_date=str(finish))],
            dimensions=[Dimension(name="pagePath"), Dimension(name="hostName")],
            metrics=[Metric(name="screenPageViews")],
            dimension_filter=FilterExpression(and_group=FilterExpressionList(expressions=[
                FilterExpression(filter=Filter(field_name="pagePath", string_filter=Filter.StringFilter(
                    match_type=Filter.StringFilter.MatchType.BEGINS_WITH, value="/artigo-"))),
                FilterExpression(filter=Filter(field_name="hostName", in_list_filter=Filter.InListFilter(
                    values=["serraseformas.com.br", "www.serraseformas.com.br"], case_sensitive=False)))
            ])),
            limit=10000,
        )
        response = client.run_report(request, timeout=60)
        if response.row_count > len(response.rows):
            print("GA4: relatório incompleto; ranking não publicado.")
            return
        if getattr(response.metadata, "subject_to_thresholding", False):
            print("GA4: relatório sujeito a limiar de privacidade; ranking não publicado.")
            return
        rows = [{"path": row.dimension_values[0].value, "views": int(row.metric_values[0].value)}
                for row in response.rows]
        dest.write_text(json.dumps({"source": "GA4", "metric": "screenPageViews", "start": str(start),
                                    "end": str(finish), "rows": rows}, ensure_ascii=False), encoding="utf-8")
        print("GA4: relatório agregado de 30 dias disponível para o gerador.")
    except Exception:
        # Não inclua erros brutos nos logs: a credencial só existe no ambiente do job.
        print("::warning::GA4 indisponível. Publicação continua sem classificação de popularidade.")

if __name__ == "__main__":
    main()
