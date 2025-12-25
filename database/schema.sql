drop table if exists app_user cascade;
drop table if exists audit_log cascade;
drop table if exists repair_history cascade;
drop table if exists part_usage cascade;
drop table if exists repair_task cascade;
drop table if exists inspection_report cascade;
drop table if exists repair_order cascade;
drop table if exists instrument cascade;
drop table if exists part cascade;
drop table if exists technician cascade;
drop table if exists client cascade;

create table client (
    id serial primary key,
    full_name varchar(255) not null,
    phone varchar(50) not null,
    email varchar(255),
    address text,
    created_at timestamp default current_timestamp
);

create table technician (
    id serial primary key,
    full_name varchar(255) not null,
    phone varchar(50) not null,
    email varchar(255),
    specialization varchar(255),
    experience_years integer check (experience_years is null or experience_years between 0 and 60),
    status varchar(50) not null default 'active' check (status in ('active', 'inactive')),
    created_at timestamp default current_timestamp
);

create table app_user (
    id serial primary key,
    username varchar(50) not null unique,
    email varchar(255) unique,
    password_hash text,
    role varchar(20) not null check (role in ('admin', 'technician', 'client')),
    client_id integer unique references client(id) on delete cascade on update cascade,
    technician_id integer unique references technician(id) on delete cascade on update cascade,
    is_active boolean not null default true,
    created_at timestamp not null default current_timestamp,
    last_login_at timestamp,
    check (
        (role = 'admin' and client_id is null and technician_id is null)
        or (role = 'client' and client_id is not null and technician_id is null)
        or (role = 'technician' and technician_id is not null and client_id is null)
    )
);

create table instrument (
    id serial primary key,
    client_id integer not null references client(id) on delete cascade on update cascade,
    instrument_type varchar(100) not null,
    brand varchar(100),
    model varchar(100),
    serial_number varchar(100),
    condition_status varchar(50),
    materials text,
    notes text,
    created_at timestamp default current_timestamp
);

create table repair_order (
    id serial primary key,
    instrument_id integer not null references instrument(id) on delete cascade on update cascade,
    technician_id integer references technician(id) on delete set null on update cascade,
    order_number varchar(50) unique not null,
    problem_description text not null,
    status varchar(50) not null default 'pending' check (status in ('pending', 'in_progress', 'completed', 'cancelled')),
    priority varchar(20) not null default 'normal' check (priority in ('low', 'normal', 'high')),
    estimated_cost decimal(10, 2) check (estimated_cost is null or estimated_cost >= 0),
    actual_cost decimal(10, 2) check (actual_cost is null or actual_cost >= 0),
    start_date date,
    estimated_completion_date date,
    actual_completion_date date,
    created_at timestamp default current_timestamp,
    updated_at timestamp default current_timestamp
);

create table inspection_report (
    id serial primary key,
    repair_order_id integer not null references repair_order(id) on delete cascade on update cascade,
    technician_id integer not null references technician(id) on delete cascade on update cascade,
    inspection_date timestamp default current_timestamp,
    defects_found text not null,
    recommendations text,
    estimated_repair_time integer,
    severity varchar(50) check (severity is null or severity in ('low', 'medium', 'high'))
);

create table repair_task (
    id serial primary key,
    repair_order_id integer not null references repair_order(id) on delete cascade on update cascade,
    technician_id integer not null references technician(id) on delete cascade on update cascade,
    task_name varchar(255) not null,
    task_type varchar(100),
    description text,
    status varchar(50) not null default 'pending' check (status in ('pending', 'in_progress', 'completed')),
    labor_cost decimal(10, 2) check (labor_cost is null or labor_cost >= 0),
    start_time timestamp,
    end_time timestamp,
    created_at timestamp default current_timestamp
);

create table part (
    id serial primary key,
    part_name varchar(255) not null,
    part_number varchar(100),
    category varchar(100),
    supplier varchar(255),
    purchase_price decimal(10, 2) check (purchase_price is null or purchase_price >= 0),
    selling_price decimal(10, 2) check (selling_price is null or selling_price >= 0),
    quantity_in_stock integer not null default 0 check (quantity_in_stock >= 0),
    min_stock_level integer not null default 0 check (min_stock_level >= 0),
    unit varchar(50),
    created_at timestamp default current_timestamp,
    updated_at timestamp default current_timestamp
);

create table part_usage (
    id serial primary key,
    repair_task_id integer not null references repair_task(id) on delete cascade on update cascade,
    part_id integer not null references part(id) on delete cascade on update cascade,
    quantity_used integer not null check (quantity_used > 0),
    unit_cost decimal(10, 2) check (unit_cost is null or unit_cost >= 0),
    usage_date timestamp default current_timestamp
);

create table repair_history (
    id serial primary key,
    instrument_id integer not null references instrument(id) on delete cascade on update cascade,
    repair_order_id integer references repair_order(id) on delete set null on update cascade,
    operation_type varchar(100) not null,
    operation_description text not null,
    performed_by integer references technician(id) on delete set null on update cascade,
    operation_date timestamp default current_timestamp,
    cost decimal(10, 2) check (cost is null or cost >= 0)
);

create table audit_log (
    id serial primary key,
    table_name varchar(100) not null,
    record_id integer not null,
    operation_type varchar(10) not null check (operation_type in ('insert', 'update', 'delete')),
    old_values jsonb,
    new_values jsonb,
    changed_by integer references app_user(id) on delete set null,
    changed_at timestamp default current_timestamp,
    ip_address varchar(50),
    user_agent text
);

create index idx_app_user_role on app_user(role);
create index idx_instrument_client on instrument(client_id);
create index idx_repair_order_instrument on repair_order(instrument_id);
create index idx_repair_order_technician on repair_order(technician_id);
create index idx_repair_order_status on repair_order(status);
create index idx_inspection_report_order on inspection_report(repair_order_id);
create index idx_repair_task_order on repair_task(repair_order_id);
create index idx_repair_history_instrument on repair_history(instrument_id);
create index idx_part_usage_task on part_usage(repair_task_id);
create index idx_audit_log_table on audit_log(table_name);
create index idx_audit_log_record on audit_log(table_name, record_id);
create index idx_audit_log_date on audit_log(changed_at);
create index idx_repair_order_created on repair_order(created_at);
create index idx_instrument_type on instrument(instrument_type);
create index idx_part_category on part(category);

create or replace function update_part_stock_on_usage()
returns trigger as $$
begin
    update part
    set quantity_in_stock = quantity_in_stock - new.quantity_used
    where id = new.part_id;
    return new;
end;
$$ language 'plpgsql';

create trigger update_part_stock_trigger after insert on part_usage
    for each row execute function update_part_stock_on_usage();

create or replace view technician_statistics as
select
    t.id,
    t.full_name,
    t.specialization,
    count(distinct ro.id) as total_orders,
    count(distinct case when ro.status = 'completed' then ro.id end) as completed_orders,
    count(distinct rt.id) as total_tasks,
    count(distinct case when rt.status = 'completed' then rt.id end) as completed_tasks,
    coalesce(sum(case when rt.status = 'completed' then rt.labor_cost else 0 end), 0) as total_revenue,
    avg(case when rt.end_time is not null and rt.start_time is not null
        then extract(epoch from (rt.end_time - rt.start_time)) / 3600.0
        else null end) as avg_task_hours
from technician t
left join repair_order ro on t.id = ro.technician_id
left join repair_task rt on t.id = rt.technician_id
where t.status = 'active'
group by t.id, t.full_name, t.specialization;

create or replace view financial_statistics as
select
    date_trunc('month', ro.created_at) as month,
    count(*) as total_orders,
    count(*) filter (where ro.status = 'completed') as completed_orders,
    coalesce(sum(ro.actual_cost), 0) as total_revenue,
    coalesce(sum(parts.parts_profit), 0) as parts_profit,
    coalesce(sum(labor.labor_revenue), 0) as labor_revenue
from repair_order ro
left join lateral (
    select sum(pu.quantity_used * (p.selling_price - p.purchase_price)) as parts_profit
    from part_usage pu
    join repair_task rt on pu.repair_task_id = rt.id
    join part p on pu.part_id = p.id
    where rt.repair_order_id = ro.id
) parts on true
left join lateral (
    select sum(rt.labor_cost) as labor_revenue
    from repair_task rt
    where rt.repair_order_id = ro.id and rt.status = 'completed'
) labor on true
group by date_trunc('month', ro.created_at)
order by month desc;

create or replace view low_stock_parts as
select
    id,
    part_name,
    part_number,
    category,
    quantity_in_stock,
    min_stock_level,
    (min_stock_level - quantity_in_stock) as shortage,
    unit
from part
where quantity_in_stock <= min_stock_level
order by (min_stock_level - quantity_in_stock) desc;

create or replace view repair_order_details as
select
    ro.id,
    ro.order_number,
    ro.status,
    ro.priority,
    ro.estimated_cost,
    ro.actual_cost,
    ro.start_date,
    ro.estimated_completion_date,
    ro.actual_completion_date,
    c.full_name as client_name,
    c.phone as client_phone,
    i.instrument_type,
    i.brand,
    i.model,
    t.full_name as technician_name,
    t.specialization,
    count(distinct rt.id) as total_tasks,
    count(distinct case when rt.status = 'completed' then rt.id end) as completed_tasks,
    count(distinct ir.id) as inspection_reports
from repair_order ro
join instrument i on ro.instrument_id = i.id
join client c on i.client_id = c.id
left join technician t on ro.technician_id = t.id
left join repair_task rt on ro.id = rt.repair_order_id
left join inspection_report ir on ro.id = ir.repair_order_id
group by ro.id, ro.order_number, ro.status, ro.priority, ro.estimated_cost, ro.actual_cost,
         ro.start_date, ro.estimated_completion_date, ro.actual_completion_date,
         c.full_name, c.phone, i.instrument_type, i.brand, i.model, t.full_name, t.specialization;

create or replace function audit_trigger_function()
returns trigger as $$
declare
    old_data jsonb;
    new_data jsonb;
    v_user integer;
    v_ip text;
    v_ua text;
begin
    v_user := nullif(current_setting('app.user_id', true), '')::integer;
    v_ip := nullif(current_setting('app.ip', true), '');
    v_ua := nullif(current_setting('app.ua', true), '');

    if tg_op = 'delete' then
        old_data := to_jsonb(old);
        insert into audit_log (table_name, record_id, operation_type, old_values, changed_by, ip_address, user_agent, changed_at)
        values (tg_table_name, old.id, 'delete', old_data, v_user, v_ip, v_ua, current_timestamp);
        return old;
    elsif tg_op = 'update' then
        old_data := to_jsonb(old);
        new_data := to_jsonb(new);
        insert into audit_log (table_name, record_id, operation_type, old_values, new_values, changed_by, ip_address, user_agent, changed_at)
        values (tg_table_name, new.id, 'update', old_data, new_data, v_user, v_ip, v_ua, current_timestamp);
        return new;
    elsif tg_op = 'insert' then
        new_data := to_jsonb(new);
        insert into audit_log (table_name, record_id, operation_type, new_values, changed_by, ip_address, user_agent, changed_at)
        values (tg_table_name, new.id, 'insert', new_data, v_user, v_ip, v_ua, current_timestamp);
        return new;
    end if;
    return null;
end;
$$ language 'plpgsql';

create trigger audit_client_trigger after insert or update or delete on client
    for each row execute function audit_trigger_function();
create trigger audit_technician_trigger after insert or update or delete on technician
    for each row execute function audit_trigger_function();
create trigger audit_instrument_trigger after insert or update or delete on instrument
    for each row execute function audit_trigger_function();
create trigger audit_repair_order_trigger after insert or update or delete on repair_order
    for each row execute function audit_trigger_function();
create trigger audit_part_trigger after insert or update or delete on part
    for each row execute function audit_trigger_function();
create trigger audit_repair_task_trigger after insert or update or delete on repair_task
    for each row execute function audit_trigger_function();
create trigger audit_part_usage_trigger after insert or update or delete on part_usage
    for each row execute function audit_trigger_function();
create trigger audit_inspection_report_trigger after insert or update or delete on inspection_report
    for each row execute function audit_trigger_function();
create trigger audit_repair_history_trigger after insert or update or delete on repair_history
    for each row execute function audit_trigger_function();
create trigger audit_app_user_trigger after insert or update or delete on app_user
    for each row execute function audit_trigger_function();

create or replace function calculate_order_total_cost(order_id integer)
returns decimal(10, 2) as $$
declare
    total_cost decimal(10, 2);
begin
    select coalesce(
        (select sum(labor_cost) from repair_task where repair_order_id = order_id and status = 'completed'), 0
    ) + coalesce(
        (select sum(pu.quantity_used * pu.unit_cost)
         from part_usage pu
         join repair_task rt on pu.repair_task_id = rt.id
         where rt.repair_order_id = order_id), 0
    ) into total_cost;
    return total_cost;
end;
$$ language 'plpgsql';

create or replace function check_part_availability(part_id integer, required_quantity integer)
returns boolean as $$
declare
    available_quantity integer;
begin
    select quantity_in_stock into available_quantity
    from part
    where id = part_id;
    return available_quantity >= required_quantity;
end;
$$ language 'plpgsql';

create or replace function calculate_technician_rating(tech_id integer)
returns decimal(5, 2) as $$
declare
    rating decimal(5, 2);
    completed_orders integer;
    total_orders integer;
begin
    select
        count(case when status = 'completed' then 1 end),
        count(*)
    into completed_orders, total_orders
    from repair_order
    where technician_id = tech_id;
    if total_orders = 0 then
        return 0;
    end if;
    rating := (completed_orders::decimal / total_orders::decimal) * 100;
    return rating;
end;
$$ language 'plpgsql';

create or replace function get_orders_report(start_date date, end_date date)
returns table (
    order_id integer,
    order_number varchar(50),
    client_name varchar(255),
    instrument_type varchar(100),
    status varchar(50),
    total_cost decimal(10, 2),
    created_date date
) as $$
begin
    return query
    select
        ro.id,
        ro.order_number,
        c.full_name,
        i.instrument_type,
        ro.status,
        coalesce(ro.actual_cost, 0),
        ro.created_at::date
    from repair_order ro
    join instrument i on ro.instrument_id = i.id
    join client c on i.client_id = c.id
    where ro.created_at::date between start_date and end_date
    order by ro.created_at desc;
end;
$$ language 'plpgsql';

create or replace function get_parts_statistics()
returns table (
    part_id integer,
    part_name varchar(255),
    category varchar(100),
    total_used integer,
    total_revenue decimal(10, 2),
    total_cost decimal(10, 2),
    profit decimal(10, 2)
) as $$
begin
    return query
    select
        p.id,
        p.part_name,
        p.category,
        coalesce(sum(pu.quantity_used), 0)::integer,
        coalesce(sum(pu.quantity_used * pu.unit_cost), 0),
        coalesce(sum(pu.quantity_used * p.purchase_price), 0),
        coalesce(sum(pu.quantity_used * (p.selling_price - p.purchase_price)), 0)
    from part p
    left join part_usage pu on p.id = pu.part_id
    group by p.id, p.part_name, p.category
    order by total_revenue desc;
end;
$$ language 'plpgsql';

create or replace function update_order_cost_on_task_change()
returns trigger as $$
declare
    order_id_val integer;
begin
    order_id_val := null;
    if tg_table_name = 'repair_task' then
        order_id_val := coalesce(new.repair_order_id, old.repair_order_id);
    elsif tg_table_name = 'part_usage' then
        select rt.repair_order_id
        into order_id_val
        from repair_task rt
        where rt.id = coalesce(new.repair_task_id, old.repair_task_id);
    end if;

    if order_id_val is not null then
        update repair_order
        set actual_cost = calculate_order_total_cost(order_id_val)
        where id = order_id_val;
    end if;

    return coalesce(new, old);
end;
$$ language 'plpgsql';

create trigger update_order_cost_on_task_change_trigger
    after insert or update or delete on repair_task
    for each row execute function update_order_cost_on_task_change();

create trigger update_order_cost_on_part_usage_trigger
    after insert or update or delete on part_usage
    for each row execute function update_order_cost_on_task_change();

create or replace function check_stock_before_usage()
returns trigger as $$
declare
    available_stock integer;
    part_name_val text;
begin
    select quantity_in_stock, part_name
    into available_stock, part_name_val
    from part
    where id = new.part_id;
    
    if available_stock < new.quantity_used then
        raise exception 'Недостаточно запчасти "%". Доступно: %, требуется: %',
            part_name_val, available_stock, new.quantity_used;
    end if;
    
    return new;
end;
$$ language 'plpgsql';

create trigger check_stock_before_usage_trigger
    before insert on part_usage
    for each row execute function check_stock_before_usage();

create index if not exists idx_client_fts on client
    using gin (to_tsvector('russian', coalesce(full_name,'') || ' ' || coalesce(phone,'') || ' ' || coalesce(email,'')));

create index if not exists idx_instrument_fts on instrument
    using gin (to_tsvector('russian', coalesce(instrument_type,'') || ' ' || coalesce(brand,'') || ' ' || coalesce(model,'') || ' ' ||
        coalesce(serial_number,'') || ' ' || coalesce(notes,'')));

create index if not exists idx_repair_order_fts on repair_order
    using gin (to_tsvector('russian', coalesce(order_number,'') || ' ' || coalesce(problem_description,'') || ' ' ||
        coalesce(status,'') || ' ' || coalesce(priority,'')));

create index if not exists idx_part_fts on part
    using gin (to_tsvector('russian', coalesce(part_name,'') || ' ' || coalesce(part_number,'') || ' ' ||
        coalesce(category,'') || ' ' || coalesce(supplier,'')));
