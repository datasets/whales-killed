# Fact sheet (excluded from DataHub sync)
Print everything below with one paste, from the dataset folder:

```
python3 - <<'E'
import csv
from collections import defaultdict
L=lambda n:list(csv.DictReader(open('data/'+n)))
I=lambda x:int(x) if x else 0
W={int(r['year']):I(r['whales_killed']) for r in L('world.csv')}
S=defaultdict(dict)
for r in L('world-species.csv'): S[r['species']][int(r['year'])]=I(r['whales_killed'])
new=max(W); C=L('countries.csv'); P=L('species.csv')
t=sum(I(r['whales_killed_since_1900']) for r in P); m=sum(W[y] for y in W if y>=1986)
print('top years',sorted(((v,y) for y,v in W.items()),reverse=True)[:4],'| newest',new,W[new],'| years as low, 1987 on:',[y for y in W if 1987<=y<new and W[y]<=W[new]])
print('since 1900',t,'| before 1986',t-m,'%.1f%%'%(100*(t-m)/t),'| yearly files',sum(W.values()))
for r in P: print(r['species'],r['whales_killed_since_1900'],'peak',r['peak_year'],r['killed_in_peak_year'],'last',r['last_year_killed'],'newest',r['killed_in_newest_year'])
B=S['Blue']; b=sum(B[y] for y in range(1929,1939)); print('blue 1929-38',b,'%.1f%%'%(100*b/sum(B.values())),'1977-79',[B[y] for y in (1977,1978,1979)],'| fin 1950s lowest',min(S['Fin'][y] for y in range(1950,1960)))
for r in C:
    if int(r['year'])==new: print(r['country'],r['whales_killed'],{k:r[k] for k in('commercial','aboriginal_subsistence','illegal') if r[k]!='0'})
T=lambda k,y:sum(I(r[k]) for r in C if int(r['year'])==y)
print(new,{k:T(k,new) for k in('commercial','aboriginal_subsistence','special_permit','illegal','unclassified')},'| subsistence a year, lowest and highest',[f(T('aboriginal_subsistence',y) for y in range(1986,new+1)) for f in(min,max)])
print('subsistence detail',[(r['country'],r['species'],r['whales_killed']) for r in L('catches.csv') if r['type']=='aboriginal subsistence' and int(r['year'])==new])
print('Indonesia',[(r['year'],r['whales_killed']) for r in C if r['country']=='Indonesia'][-4:],'| Iceland',[(r['year'],r['whales_killed']) for r in C if r['country']=='Iceland'][-5:])
print('1984-1989',[W[y] for y in range(1984,1990)],'| rows',{n:len(L(n)) for n in('world.csv','world-species.csv','countries.csv','catches.csv','species.csv')})
E
```

- 1964: 82,194 (27,218 north, 54,976 south); next 1960 with 79,464. 2024: 1,085. No year from 1995 to 2023 was as low; 1994 had 880.
- Since 1900: 2,937,814, of which 2,878,228 (98.0%) before 1986. The yearly files add to 2,927,000; the other 10,814 are Soviet North Pacific catches the paper gives only as a sum (sperm 5,600; Bryde's 3,466; right 765; minke 689; gray 149; unspecified 145).
- Peaks: blue 30,727 (1930), fin 31,530 (1954; 31,451 in 1937), humpback 16,246 (1959), sei 25,753 (1964), sperm 36,090 (1966), minke 12,731 (1976). Fin whales, lowest year of the 1950s: 22,152.
- Blue whales: 379,185 in all; 172,418 (45.5%) in 1929–1938; 3 in 1978, none since.
- 2024: Norway 415 and Japan 322 are 737 of 1,085 (67.9%), all commercial. Subsistence 345 (31.8%): Greenland 146 (143 minke), Russia 132 gray, United States 64 bowhead, Canada 2 bowhead, Saint Vincent 1 humpback. Illegal 3: United States 2 bowhead, South Korea 1 minke. Subsistence catches range from 184 to 412 a year since 1986.
- Soviet catch: 534,204, of which 178,811 (33.5%) were not reported (the paper's abstract, page 37).
- The paper's page 41 says "A further 69,466 were killed in 1964". Its Tables 4 and 5 add to 82,194 that year. The tables' yearly figures add up to their printed decade totals and, with the undated Soviet catches, to Table 1 for every species, so the tables are used. The one slip in them: the 1900 southern total is printed as 0, but 8 humpbacks are listed.
- OWID's chart file has 4,969 for 1985, because the IWC table starts with the 1985/86 Antarctic season (Japan 1,941, USSR 3,028). The paper has 7,937 for the whole of 1985, used here. For every other year and named species our figures match OWID's.
- OWID's notes say Soviet illegal catches are missing before 1985. The paper's Table 4 heading says it includes "corrected Soviet data (1948–79)", and its methods say revised totals replaced those in the IWC database; only the 10,814 above lack a year.
- Overlap 1986–1999: the paper's industrial catches and the IWC's commercial plus special permit catches are equal for all but 8 pairs of year and species, and differ by 21 whales at most.
- Types in the source: commercial = C, Co (under objection) and Cr (under reservation). Special permit = S and S*. OWID doesn't explain S* (nine Japanese rows, 2005–2013) or U (every Indonesian row).
- A country and year with no row is not in the source table. "No catch" rows are kept as 0 (Iceland 2019, for example).
- Cross-check: a conservation group's statement to the 2024 IWC meeting has Norway at 413 minke whales by 26 August 2024 ([EIA](https://eia-international.org/wp-content/uploads/IWC69-Opening-Statement-by-EIA-September-2024-FINAL.pdf), seen through a search summary); the full year here is 415.
