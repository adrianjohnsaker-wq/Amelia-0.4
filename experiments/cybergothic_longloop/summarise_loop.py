import lzma,json,collections,statistics as st,sys
r=json.load(lzma.open(sys.argv[1]))
G=collections.defaultdict(list)
for e in r: G[(e['arm'],e['RHO'],e['LAM'],e['WIRE'],e['S0'])].append(e)
names={(0,0,0):'control',(0.05,0,0):'expenditure only',(0.05,0.01,0):'capture 0.01',(0.05,0.1,0):'capture 0.1',(0.05,0,0.1):'wiring 0.1',(0.05,0,1):'wiring 1',(0.05,0.01,0.1):'capture+wiring'}
arms=sorted({k[0] for k in G}); Ss=sorted({k[4] for k in G}); loops=sorted({k[1:4] for k in G},key=lambda x:list(names).index(x) if x in names else 99)
for arm in arms:
    print(arm,'survival (n) by S0:',Ss)
    for lp in loops:
        print(' ',names.get(lp,lp).ljust(18),' '.join('%.2f'%(sum(e['survived'] for e in G[(arm,*lp,S)])/len(G[(arm,*lp,S)])) for S in Ss),
              '| births',' '.join('%4.0f'%st.mean(e['births'] for e in G[(arm,*lp,S)]) for S in Ss),
              '| Szmean',' '.join('%.2f'%st.mean(e['Sz_mean'][-1] for e in G[(arm,*lp,S)]) for S in Ss),
              '| gates',' '.join('%2.0f'%st.mean(e['gates_added'] for e in G[(arm,*lp,S)]) for S in Ss))
