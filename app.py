from pathlib import Path
from fastapi import FastAPI,Query,HTTPException
from fastapi.responses import FileResponse,Response
from planner import evaluate,ANALYSTS
import csv,io
ROOT=Path(__file__).parent
app=FastAPI(title='Audit Review Capacity Planner')
def run(seed,n,capacity,absence):
    if absence!='none' and absence not in dict(ANALYSTS):raise HTTPException(422,'Unknown analyst')
    return evaluate(seed,n,capacity,absence)
@app.get('/api/plan')
def plan(seed:int=Query(271,ge=0,le=999999),n:int=Query(144,ge=20,le=300),capacity:int=Query(3,ge=0,le=6),absence:str='none'):
    return run(seed,n,capacity,absence)
@app.get('/api/plan.csv')
def export(seed:int=Query(271,ge=0,le=999999),n:int=Query(144,ge=20,le=300),capacity:int=Query(3,ge=0,le=6),absence:str='none',method:str='optimal'):
    if method not in ('greedy','optimal'):raise HTTPException(422,'Unknown method')
    rows=run(seed,n,capacity,absence)['methods'][method]['rows']
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return Response(s.getvalue(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename=fictional-audit-plan.csv'})
@app.get('/')
def home():return FileResponse(ROOT/'index.html')
@app.get('/style.css')
def css():return FileResponse(ROOT/'style.css',media_type='text/css')
@app.get('/ui.js')
def js():return FileResponse(ROOT/'ui.js',media_type='application/javascript')
