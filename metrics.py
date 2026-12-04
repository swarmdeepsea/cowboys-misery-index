import pandas as pd, numpy as np, json, math
from math import erf, sqrt
g=pd.read_csv('games.csv'); g=g[(g.season>=2000)&g.home_score.notna()].copy()
p=pd.read_csv('pbp_game_summary.csv')
fix={'STL':'LA','SD':'LAC','OAK':'LV','LAR':'LA'}
for c in ['home_team','away_team']:
    g[c]=g[c].replace(fix); p[c]=p[c].replace(fix)
g=g.merge(p[['game_id','home_max_wp','home_min_wp','max_diff','min_diff','diff_q4']],on='game_id',how='left')
print('pbp match',g.home_max_wp.notna().mean())
rows=[]
for side,opp in [('home','away'),('away','home')]:
    s=1 if side=='home' else -1
    d=pd.DataFrame({'game_id':g.game_id,'season':g.season,'game_type':g.game_type,'week':g.week,'gameday':g.gameday,'weekday':g.weekday,'gametime':g.gametime,
      'team':g[f'{side}_team'],'opp':g[f'{opp}_team'],'pf':g[f'{side}_score'],'pa':g[f'{opp}_score'],
      'spread':g.spread_line*s,  # positive = team favored (spread_line is home favored by)
      'div':g.div_game,'ot':g.overtime,
      'max_wp':g.home_max_wp if side=='home' else 1-g.home_min_wp,
      'max_lead':g.max_diff if side=='home' else -g.min_diff,
      'lead_q4':g.diff_q4*s})
    rows.append(d)
t=pd.concat(rows,ignore_index=True)
t['win']=(t.pf>t.pa).astype(float); t.loc[t.pf==t.pa,'win']=0.5
t['loss']=(t.pf<t.pa)
t['p_win']=t.spread.apply(lambda x: 0.5*(1+erf(x/(13.45*sqrt(2)))) if pd.notna(x) else np.nan)
t['playoff']=t.game_type!='REG'
t['blown']=t.loss&(t.max_wp>=0.80)&(t.max_lead>0)
t['blown_q4']=t.loss&(t.lead_q4>0)
t['upset_loss']=t.loss&(t.spread>=3)
t['prime']=(t.gametime>='19:00')|((t.weekday=='Thursday')&(t.gameday.str[5:7]=='11')&(t.gameday.str[8:10].astype(int)>=22))
t['prime_loss']=t.loss&t.prime
t['div_loss']=t.loss&(t['div']==1)
t['to_csv']=0
t.to_csv('team_games.csv',index=False); t0=t
seasons=sorted(t.season.unique())
res={}
for team,d in t.groupby('team'):
    reg=d[~d.playoff]; po=d[d.playoff]
    per=[]
    for yr,ds in d.groupby('season'):
        r=ds[~ds.playoff]; pp=ds[ds.playoff]
        r=r.sort_values('gameday'); half=r.head(len(r)//2)
        per.append(dict(season=int(yr),w=float(r.win.sum()),l=int(r.loss.sum()),exp=round(float(r.p_win.sum()),2),
          po_w=int(pp.win.sum()),po_l=int(pp.loss.sum()),made=len(pp)>0,
          first_half=round(float(half.win.mean()),3) if len(half) else None,
          blown=int(ds.blown.sum()),prime_l=int(ds.prime_loss.sum())))
    per=pd.DataFrame(per)
    full=per[per.season<2026]
    false_hope=int(((full.first_half>=0.625)&(full.po_w==0)).sum())
    one_done=int(((full.made)&(full.po_w==0)).sum())
    conf=int(po[po.game_type=='CON'].shape[0]); sb_w=int(po[(po.game_type=='SB')&(po.win==1)].shape[0])
    losses=int(d.loss.sum())
    res[team]=dict(team=team,games=len(d),wins=float(d.win.sum()),losses=losses,
      blown=int(d.blown.sum()),blown_q4=int(d.blown_q4.sum()),
      blown_rate=round(d.blown.sum()/max(losses,1),3),
      exp_wins=round(float(reg.p_win.sum()),1),act_wins=float(reg.win.sum()),
      vegas_gap=round(float(reg.win.sum()-reg.p_win.sum()),1),
      upset_losses=int(d.upset_loss.sum()),
      po_w=int(po.win.sum()),po_l=int(po.loss.sum()),po_apps=int(per.made.sum()),
      one_and_done=one_done,false_hope=false_hope,conf_games=conf,sb_wins=sb_w,
      po_upset_losses=int((po.loss&(po.spread>0)).sum()),
      hope=round(float(reg.p_win.mean()),3),blown_list=d[d.blown].sort_values('max_wp',ascending=False).head(12)[['season','week','game_type','opp','pf','pa','max_wp','max_lead']].to_dict('records'),
      prime_losses=int(d.prime_loss.sum()),prime_games=int(d.prime.sum()),
      div_losses=int(d.div_loss.sum()),
      avg_spread=round(float(reg.spread.mean()),2),
      seasons=per.to_dict('records'))
df=pd.DataFrame(res.values()).set_index('team')
# Misery components (per-season normalized where needed)
n=df.games/ (df.games.mean())
comp=pd.DataFrame({
 'heartbreak':df.blown/df.losses.clip(lower=1),          # share of losses that were blown with >=80% WP
 'playoff_pain':(df.one_and_done+df.po_upset_losses)/(df.po_apps.clip(lower=1))*np.sqrt(df.po_apps),  # repeated early exits
 'false_hope':df.false_hope,
 'vegas_letdown':-df.vegas_gap,
 'spotlight':df.prime_losses,
 'no_payoff':-(df.conf_games*1+df.sb_wins*2),
})
z=(comp-comp.mean())/comp.std()
w={'heartbreak':1,'playoff_pain':1.25,'false_hope':1,'vegas_letdown':0.75,'spotlight':0.75,'no_payoff':1.25}
df['misery']=sum(z[k]*v for k,v in w.items())
df['misery']=((df.misery-df.misery.min())/(df.misery.max()-df.misery.min())*100).round(1)
for k in comp: df['z_'+k]=z[k].round(2)
df=df.sort_values('misery',ascending=False)
print(df[['misery','blown','one_and_done','false_hope','vegas_gap','prime_losses','conf_games','sb_wins','po_w','po_l']].to_string())
out=df.reset_index().to_dict('records')
dal=t[(t.team=='DAL')]
riv=dal[dal.div_loss].groupby('opp').size().to_dict()
lb=dal[dal.blown].sort_values('gameday').iloc[-1]
latest=dict(season=int(lb.season),week=int(lb.week),opp=lb.opp,pf=float(lb.pf),pa=float(lb.pa),max_wp=float(lb.max_wp),max_lead=float(lb.max_lead),gameday=lb.gameday)
json.dump(dict(weights=w,teams=out,rivals={k:int(v) for k,v in riv.items()},asof=str(t.gameday.max()),latest_blown=latest),open('misery.json','w'),default=float)
# slim copy for the web page
j=json.load(open('misery.json'))
for t in j['teams']:
    t['n_seasons']=len(t['seasons'])
    if t['team']!='DAL': t.pop('seasons'); t.pop('blown_list')
    for k,v in list(t.items()):
        if isinstance(v,float): t[k]=round(v,3)
json.dump(j,open('misery.web.json','w'),separators=(',',':'))
# every Cowboys game, compact, for the heatmap: [season, week, playoff, opp, pf, pa, peak win %, spotlight, division, blown]
dg=t0[t0.team=='DAL'].sort_values('gameday')
j['dal_games']=[[int(r.season),int(r.week),int(r.playoff),r.opp,int(r.pf),int(r.pa),int(round((r.max_wp if r.max_wp==r.max_wp else 0)*100)),int(r.prime),int(r['div']==1),int(r.blown)] for _,r in dg.iterrows()]
# robustness: Dallas rank under every 0.5/1/2 weighting of the six inputs
import itertools
Z=df[['z_'+k for k in comp.columns]].values; teams=list(df.index); ranks=[]
for wv in itertools.product([0.5,1,2],repeat=len(comp.columns)):
    sc=Z@np.array(wv); order=np.argsort(-sc); ranks.append(int(list(order).index(teams.index('DAL')))+1)
j['robust']={'n':len(ranks),'rank1':ranks.count(1),'top3':sum(r<=3 for r in ranks),'worst':max(ranks),'median':float(np.median(ranks))}
json.dump(j,open('misery.web.json','w'),separators=(',',':'))
print(j['robust'])
