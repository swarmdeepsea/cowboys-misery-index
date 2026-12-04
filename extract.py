import pandas as pd, glob
cols=['game_id','season','season_type','home_team','away_team','home_wp','total_home_score','total_away_score','qtr','game_seconds_remaining']
out=[]
for f in sorted(glob.glob('pbp/*.parquet')):
    d=pd.read_parquet(f,columns=cols)
    d=d.dropna(subset=['home_wp'])
    d=d[d.game_seconds_remaining<3595]  # opening-kickoff rows carry a bogus WP in early seasons
    d['diff']=d.total_home_score-d.total_away_score
    g=d.groupby('game_id').agg(home_team=('home_team','first'),away_team=('away_team','first'),season=('season','first'),
        home_max_wp=('home_wp','max'),home_min_wp=('home_wp','min'),max_diff=('diff','max'),min_diff=('diff','min'))
    # lead entering 4th quarter / with <5 min
    q4=d[d.game_seconds_remaining<=900].groupby('game_id')['diff'].first().rename('diff_q4')
    g=g.join(q4)
    out.append(g.reset_index()); print(f,len(g))
pd.concat(out).to_csv('pbp_game_summary.csv',index=False)
