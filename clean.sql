set threads=4;
create table raw_orders as select * from read_csv_auto('raw/orders.csv',types={'created_at':'VARCHAR'});
create table stores as from 'raw/stores.csv';
create table users as select * from 'raw/customers.csv' join 'raw/experiment_assignment.csv' using(customer_id);
create table cost as from 'raw/cost_sheet.json';
create table events as
select r.* exclude(city),s.city,night_enabled,
created_at::timestamp + if(ends_with(created_at,'Z'),interval 330 minute,interval 0 minute) as ist
from raw_orders r join stores s using(store_id);
create table valid as select distinct * exclude(source_system,created_at) from events where not is_test;
create table refunds as select regexp_replace(order_id,'-R$','') order_id,-sum(gmv) refund from valid where status='REFUNDED' group by 1;
create table delivered as select v.*,coalesce(refund,0) refunded,experiment_group,
hour(ist) hr,if(hour(ist)<4,'Night','Day') band,ist::date dt,
date_trunc('week',ist)::date wk,(delivered_minutes<=promised_minutes)::int timely
from valid v left join refunds using(order_id) join users using(customer_id)
where status='DELIVERED';
create table launch as select d.*,gross_margin_on_goods*(gmv-discount)+delivery_fee revenue,
rider_cost_per_order rider,packaging_cost_per_order pack,
revenue-rider-pack variable_cm
from delivered d join 'raw/cost_rider_by_hour.csv' h on hr=h.hour cross join cost
where dt>=date '2026-09-28';
create table nights as
select s.city,s.store_id,t::date dt,night_store_cost_per_store_per_night_inr fixed,count(l.order_id) n
from stores s cross join generate_series(date '2026-09-28',date '2026-11-22',interval 1 day) a(t)
cross join cost left join launch l on l.store_id=s.store_id and l.dt=t and l.band='Night'
where s.night_enabled group by all;
-- Distribute idle costs within city-week for additive drilldowns.
create table facts as
with idle as (select city,date_trunc('week',dt) wk,sum(if(n=0,fixed,0))/sum(n) extra from nights group by all)
select l.*,if(band='Night',fixed/n+extra,0) store_cost,variable_cm-store_cost cm
from launch l left join nights using(store_id,dt,city) left join idle using(city,wk);
