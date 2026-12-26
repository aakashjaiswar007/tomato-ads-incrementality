"""Run from the folder holding the CSVs: python analysis.py"""
import duckdb, numpy as np
db = duckdb.connect("tomato.db")
for t in ["orders","ad_clicks","ad_impressions","campaigns","restaurants","sessions","calendar"]:
    db.execute(f"create or replace table raw_{t} as from '{t}.csv'")

# --- models: fix city aliases, keep one row per order_id ---
db.execute("""create or replace table fct_orders as
select * replace(case city when 'New Delhi' then 'Delhi' when 'Calcutta' then 'Kolkata'
  when 'Bangalore' then 'Bengaluru' when 'Bombay' then 'Mumbai' else city end as city),
  (order_ts::date - date '2026-04-06')//7 + 1 as week_no
from raw_orders qualify row_number() over(partition by order_id order by order_ts)=1""")
db.execute("create or replace table dim_restaurant as from raw_restaurants")
db.execute("create or replace table fct_clicks as from raw_ad_clicks")
# attribution: order links to the latest click by same customer+restaurant in the previous 24h
db.execute("""create or replace table fct_attributed as
select o.*, c.click_id from fct_orders o asof join fct_clicks c
on o.customer_id=c.customer_id and o.restaurant_id=c.restaurant_id and o.order_ts>=c.click_ts
where o.order_ts <= c.click_ts + interval 24 hour and o.status='delivered'""")

tests = {
 "order_id unique": "select count(*)-count(distinct order_id) from fct_orders",
 "restaurant_id unique": "select count(*)-count(distinct restaurant_id) from dim_restaurant",
 "order restaurant exists": "select count(*) from fct_orders anti join dim_restaurant using(restaurant_id)",
 "click restaurant exists": "select count(*) from fct_clicks anti join dim_restaurant using(restaurant_id)",
 "cost not null": "select count(*) from fct_clicks where cost_inr is null",
 "9 cities": "select count(distinct city)-9 from fct_orders"}
for name, sql in tests.items():
    n = db.execute(sql).fetchone()[0]; print("PASS" if n==0 else f"FAIL({n})", name)

D = "status='delivered'"
Q = {
1:f"select sum(items_value_inr) from fct_orders where {D}",
2:"select count(distinct restaurant_id) from fct_clicks",
3:"select (select count(*) from fct_clicks)/sum(impressions) from raw_ad_impressions",
4:"select count(distinct click_id)/(select count(*) from fct_clicks) from fct_attributed",
5:"select sum(cost_inr) from fct_clicks",
6:"select sum(items_value_inr)/(select sum(cost_inr) from fct_clicks) from fct_attributed",
7:"""with i as (select city,sum(impressions) n from raw_ad_impressions join raw_campaigns using(campaign_id) join dim_restaurant using(restaurant_id) group by 1),
  k as (select city,count(*) n from fct_clicks join dim_restaurant using(restaurant_id) group by 1)
  select city,k.n/i.n ctr from i join k using(city) order by ctr desc limit 1""",
8:"""with a as (select restaurant_id,count(distinct click_id) n from fct_attributed group by 1),
  k as (select restaurant_id,count(*) n from fct_clicks group by 1)
  select cuisine,sum(coalesce(a.n,0))/sum(k.n) cvr from k left join a using(restaurant_id) join dim_restaurant using(restaurant_id) group by 1 order by cvr desc limit 1""",
9:f"""select restaurant_id in (select restaurant_id from fct_clicks) ran_boost, avg(items_value_inr) aov from fct_orders
  where {D} and order_ts >= case when city in ('Bengaluru','Hyderabad','Pune','Chennai') then timestamp '2026-06-01' else timestamp '2026-07-27' end group by 1""",
10:f"""select week_no,gmv,gmv/prev-1 change from (select week_no,sum(items_value_inr) gmv,lag(sum(items_value_inr)) over(order by week_no) prev
  from fct_orders where city='Kolkata' and {D} group by 1) order by gmv limit 1""",
11:"select avg((status='cancelled')::int) cancelled,avg((status='payment_failed')::int) failed from fct_orders",
12:"select restaurant_id,sum(cost_inr) s from fct_clicks group by 1 order by s desc limit 1",
13:"""select sum(s) filter(r<=ceil(n*0.1))/sum(s) from (select sum(cost_inr) s,row_number() over(order by sum(cost_inr) desc) r,count(*) over() n from fct_clicks group by restaurant_id)""",
14:f"select sum(items_value_inr) filter(week_no=21)/sum(items_value_inr) filter(week_no=20)-1 from fct_orders where {D}",
15:"select count(distinct customer_id) from fct_orders o where status='delivered' and exists(select 1 from fct_clicks c where c.customer_id=o.customer_id and c.restaurant_id=o.restaurant_id and c.click_ts<=o.order_ts)"}
for i,s in Q.items(): print(f"Q{i}:", db.execute(s).fetchall())

# --- incrementality: city-level difference-in-differences ---
early = ['Bengaluru','Hyderabad','Pune','Chennai']
w = db.execute(f"select city,week_no,count(*) n,sum(items_value_inr) gmv from fct_orders where {D} and week_no<=16 group by all").df()
T = {7:2.365}  # t critical value, 9 cities - 2 = 7 df
spend = db.execute(f"select sum(cost_inr) from fct_clicks join dim_restaurant using(restaurant_id) where city in {tuple(early)} and click_ts>='2026-06-01' and click_ts<'2026-07-27'").fetchone()[0]
def welch(x):
    a=x[x.index.isin(early)]; b=x[~x.index.isin(early)]
    d=a.mean()-b.mean(); se=np.sqrt(a.var()*(1/len(a)+1/len(b))*3/7+b.var()*(1/len(a)+1/len(b))*4/7)
    return d, d-T[7]*se, d+T[7]*se
for m in ["n","gmv"]:
    p=w.pivot(index="city",columns="week_no",values=m); lg=np.log(p)
    eff=welch(lg.loc[:,9:16].mean(axis=1)-lg.loc[:,1:8].mean(axis=1))
    base=p.loc[early,9:16].sum().sum()
    inc=[base*(1-np.exp(-e)) for e in eff]
    print(f"DiD {m}: effect% {[round(float(np.expm1(e))*100,2) for e in eff]} incremental {[round(float(v)) for v in inc]}")
    if m=="gmv": print("incremental ROAS (est, low, high):",[round(float(v/spend),2) for v in inc])
    gap=lg.loc[early,1:8].mean()-lg.drop(early).loc[:,1:8].mean()
    print("  pre-trend slope per week %:", round(float(np.polyfit(range(8),gap.values,1)[0])*100,2))

# --- week 21 (24-30 Aug) Kolkata ---
print(db.execute("""with o as (select week_no,count(*) attempts,count(*) filter(status='delivered') d,sum(items_value_inr) filter(status='delivered') gmv from fct_orders where city='Kolkata' and week_no in (20,21) group by 1),
s as (select (date-date '2026-04-06')//7+1 week_no,sum(sessions) s from raw_sessions where city='Kolkata' group by 1)
select week_no,s traffic,d/s conversion,gmv/d aov,gmv from o join s using(week_no) order by 1""").df())
print(db.execute("""select week_no,app_version,payment_method,count(*) n,avg((status='payment_failed')::int) fail_rate from fct_orders
where city='Kolkata' and platform='android' and week_no in (20,21) and payment_method='UPI' group by all order by 1,2""").df())
