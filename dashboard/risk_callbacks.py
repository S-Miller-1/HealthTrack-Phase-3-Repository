"""Dash visual and CSV-download extension for authorized HealthTrack charts."""
import csv, io
from dash import Input, Output, State, dcc, html, ctx
import plotly.graph_objects as go
from app.database import SessionLocal
from app.security import current_user
from app.models import Patient
from app.risk_router import protected, csv_safe
from app.risk_service import assess_patient, risk_history


def register_risk_callbacks(dashboard):
    @dashboard.callback(Output('risk-refresh','data'),Output('risk-status','children'),
                        Input('risk-generate','n_clicks'),Input('auth','data'),Input('patient','value'),
                        prevent_initial_call=True)
    def generate(_clicks,auth,patient_id):
        if ctx.triggered_id != 'risk-generate':
            return None, ''
        if not auth or not patient_id:
            return None,'Sign in and select a patient first.'
        try:
            with SessionLocal() as db:
                user=current_user(token=auth['token'],db=db)
                protected(db,user,int(patient_id))
                result=assess_patient(db,int(patient_id))
                return result['assessment_id'],'Assessment saved. All suggestions require human review.'
        except Exception:
            return None,'Could not generate assessment. Check access and system logs.'

    @dashboard.callback(Output('risk-overview','children'),Output('risk-trend','figure'),
                        Input('live-store','data'),Input('risk-refresh','data'),
                        Input('patient','value'),Input('auth','data'))
    def render(_live,_refresh,patient_id,auth):
        fig=go.Figure()
        fig.update_layout(title='Historical risk scores',template='plotly_white',
                          margin=dict(l=40,r=20,t=45,b=40),height=280)
        if not auth or not patient_id:
            return 'Sign in to view risk assessments.',fig
        try:
            with SessionLocal() as db:
                user=current_user(token=auth['token'],db=db)
                protected(db,user,int(patient_id))
                rows=risk_history(db,int(patient_id),limit=30)
            if not rows:
                return 'No assessments saved yet. Choose Generate Assessment.',fig
            chronological=list(reversed(rows))
            fig.add_trace(go.Scatter(x=[v['created_at'] for v in chronological],
                                     y=[v['score'] for v in chronological],
                                     mode='lines+markers',name='Rule-based score'))
            fig.update_yaxes(range=[0,100],title='Score (0–100)')
            latest=rows[0]
            factors=', '.join(f["code"]+' (+'+str(f['points'])+')' for f in latest['factors']) or 'None'
            probability=latest['prediction'].get('probability')
            forecast=(f"Synthetic forecast: {probability*100:.1f}% (NOT CLINICALLY VALIDATED)"
                      if probability is not None else 'Forecast unavailable (need 5 readings/model).')
            return html.Div([
                html.Strong(f"{latest['level'].upper()} • {latest['score']}/100",
                            style={"color":latest["color"],"fontSize":"1.5rem"}),
                html.P('Contributing factors: '+factors),
                html.P(forecast),
                html.P('Trend: '+latest['trend']['direction']),
                html.P('System-generated suggestions: '+ ' '.join(latest['recommendations'])),
            ]),fig
        except Exception:
            return 'Risk records unavailable or access expired.',fig

    @dashboard.callback(Output('risk-download','data'),Input('risk-export','n_clicks'),
                        State('auth','data'),State('patient','value'),prevent_initial_call=True)
    def export(_clicks,auth,patient_id):
        if not auth or not patient_id:
            return None
        try:
            with SessionLocal() as db:
                user=current_user(token=auth['token'],db=db)
                protected(db,user,int(patient_id))
                rows=list(reversed(risk_history(db,int(patient_id),limit=100)))
            if not rows:
                return None
            stream=io.StringIO(newline='');writer=csv.writer(stream)
            writer.writerow(['assessment_id','date','score','risk_level','trend','factors','system_generated_suggestions'])
            for row in rows:
                writer.writerow([row['assessment_id'],csv_safe(row['created_at']),row['score'],
                                 csv_safe(row['level']),csv_safe(row['trend']['direction']),
                                 csv_safe('; '.join(f['code']+': '+str(f['points']) for f in row['factors'])),
                                 csv_safe(' | '.join(row['recommendations']))])
            return {'content':stream.getvalue(),'filename':f'healthtrack_risk_{int(patient_id)}.csv',
                    'type':'text/csv'}
        except Exception:
            return None
