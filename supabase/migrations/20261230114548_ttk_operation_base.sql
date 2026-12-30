-- TTK Ponte: domain tables, least-privilege access, and transactional operations.
create schema ttk_private;
revoke all on schema ttk_private from public, anon, authenticated;
grant usage on schema ttk_private to authenticated;

create table public.ttk_members (
  user_id uuid primary key references auth.users(id),
  role text not null check (role in ('owner','executor')),
  active boolean not null default true,
  created_at timestamptz not null default now()
);
create table public.ttk_batches (
  id uuid primary key default gen_random_uuid(), title text not null, objective text not null,
  status text not null default 'draft' check (status in ('draft','approved','closed')),
  created_at timestamptz not null default now()
);
create table public.ttk_videos (
  id uuid primary key default gen_random_uuid(), batch_id uuid not null references public.ttk_batches,
  title text not null, priority integer not null default 0, assignee uuid references public.ttk_members(user_id),
  phase text not null default 'backlog' check (phase in ('backlog','script','production','editing','review','publication','analysis')),
  created_at timestamptz not null default now()
);
create table public.ttk_templates (
  id uuid primary key default gen_random_uuid(), title text not null, created_at timestamptz not null default now()
);
create table public.ttk_template_versions (
  id uuid primary key default gen_random_uuid(), template_id uuid not null references public.ttk_templates,
  version integer not null, instructions text not null, variables jsonb not null default '[]', criteria text not null,
  approved boolean not null default false, created_at timestamptz not null default now(), unique(template_id,version)
);
create table public.ttk_missions (
  id uuid primary key default gen_random_uuid(), video_id uuid not null unique references public.ttk_videos,
  revision integer not null default 1, status text not null default 'draft' check (status in ('draft','queued','active','blocked','review','completed')),
  current_version uuid, final_artifact uuid, created_at timestamptz not null default now()
);
create table public.ttk_mission_versions (
  id uuid primary key default gen_random_uuid(), mission_id uuid not null references public.ttk_missions,
  version integer not null, template_version_id uuid not null references public.ttk_template_versions,
  prompt text not null, scope text not null, approved boolean not null default false,
  created_at timestamptz not null default now(), unique(mission_id,version)
);
alter table public.ttk_missions add foreign key(current_version) references public.ttk_mission_versions;
create table public.ttk_sessions (
  id uuid primary key default gen_random_uuid(), user_id uuid not null references public.ttk_members,
  client text not null check(client in ('codex','claude')), execution_id text not null, native_session boolean not null default false,
  heartbeat timestamptz not null default now(), created_at timestamptz not null default now(),
  unique(user_id,client,execution_id)
);
create table public.ttk_leases (
  video_id uuid primary key references public.ttk_videos, mission_id uuid not null references public.ttk_missions,
  session_id uuid not null references public.ttk_sessions, token bigint not null default 1, expires_at timestamptz not null
);
create table public.ttk_artifacts (
  id uuid primary key default gen_random_uuid(), mission_id uuid not null references public.ttk_missions,
  session_id uuid not null references public.ttk_sessions, object_key text not null unique,
  sha256 text not null check(sha256 ~ '^[0-9a-f]{64}$'), kind text not null, bytes bigint not null check(bytes >= 0),
  created_at timestamptz not null default now()
);
alter table public.ttk_missions add foreign key(final_artifact) references public.ttk_artifacts;
create table public.ttk_events (
  id uuid primary key default gen_random_uuid(), mission_id uuid not null references public.ttk_missions,
  session_id uuid not null references public.ttk_sessions, revision integer not null, kind text not null
    check(kind in ('checkpoint','attempt','error','handoff','validation','specialist','delivery')),
  summary text not null, evidence jsonb not null default '{}', next_action text not null,
  request_id uuid not null, created_at timestamptz not null default now(),
  unique(mission_id,request_id)
);
create table public.ttk_approvals (
  id uuid primary key default gen_random_uuid(), kind text not null check(kind in ('batch','template','mission','publication','proposal')),
  target_id uuid not null, decision text not null check(decision in ('approved','rejected')),
  owner_id uuid not null references public.ttk_members, reason text not null default '', created_at timestamptz not null default now()
);
create table public.ttk_budgets (
  id uuid primary key default gen_random_uuid(), month date not null check(extract(day from month)=1),
  batch_id uuid references public.ttk_batches, currency text not null check(currency ~ '^[A-Z]{3}$'),
  amount numeric(14,4) not null check(amount >= 0), unique nulls not distinct(month,batch_id)
);
create table public.ttk_costs (
  id uuid primary key default gen_random_uuid(), mission_id uuid not null references public.ttk_missions,
  session_id uuid not null references public.ttk_sessions, month date not null, batch_id uuid not null references public.ttk_batches,
  tool text not null, currency text not null, estimate numeric(14,4) not null check(estimate >= 0),
  actual numeric(14,4) check(actual >= 0), created_at timestamptz not null default now()
);
create table public.ttk_publications (
  id uuid primary key default gen_random_uuid(), mission_id uuid not null references public.ttk_missions,
  artifact_id uuid not null references public.ttk_artifacts, approval_id uuid not null references public.ttk_approvals,
  channel text not null, url text not null, published_at timestamptz not null, unique(mission_id,artifact_id,channel)
);
create table public.ttk_metrics (
  id uuid primary key default gen_random_uuid(), publication_id uuid not null references public.ttk_publications,
  observed_at timestamptz not null, source text not null, values jsonb not null
);
create table public.ttk_proposals (
  id uuid primary key default gen_random_uuid(), user_id uuid not null references public.ttk_members,
  mission_id uuid references public.ttk_missions, kind text not null check(kind in ('topic','batch','standard')),
  title text not null, evidence text not null, status text not null default 'pending' check(status in ('pending','approved','rejected')),
  created_at timestamptz not null default now()
);
create table public.ttk_learning_refs (
  id uuid primary key default gen_random_uuid(), mission_id uuid not null references public.ttk_missions,
  path text not null, commit_sha text not null, created_at timestamptz not null default now()
);

create function ttk_private.role() returns text language sql stable security definer set search_path='' as $$
 select role from public.ttk_members where user_id=auth.uid() and active
$$;
revoke all on function ttk_private.role() from public;
grant execute on function ttk_private.role() to authenticated;

-- Executors can read eligible, assigned or previously held work; owners see all.
create function ttk_private.can_read_video(p_video uuid) returns boolean language sql stable security definer set search_path='' as $$
 select coalesce(ttk_private.role()='owner' or (
   ttk_private.role()='executor' and exists(select 1 from public.ttk_videos v
   join public.ttk_batches b on b.id=v.batch_id
   join public.ttk_missions m on m.video_id=v.id
   where v.id=p_video and b.status='approved' and (v.assignee is null or v.assignee=auth.uid())
   and (m.status in ('queued','active') or exists(select 1 from public.ttk_leases l join public.ttk_sessions s on s.id=l.session_id where l.video_id=v.id and s.user_id=auth.uid())))),false)
$$;
create function ttk_private.can_read_mission(p_mission uuid) returns boolean language sql stable security definer set search_path='' as $$
 select coalesce((select ttk_private.can_read_video(video_id) from public.ttk_missions where id=p_mission),false)
$$;
revoke all on function ttk_private.can_read_video(uuid),ttk_private.can_read_mission(uuid) from public;
grant execute on function ttk_private.can_read_video(uuid),ttk_private.can_read_mission(uuid) to authenticated;

do $$ declare t text; begin
 foreach t in array array['members','batches','videos','templates','template_versions','missions','mission_versions','sessions','leases','artifacts','events','approvals','budgets','costs','publications','metrics','proposals','learning_refs'] loop
  execute format('alter table public.ttk_%I enable row level security',t);
  execute format('revoke all on public.ttk_%I from public, anon, authenticated',t);
  execute format('grant select on public.ttk_%I to authenticated',t);
  execute format('create policy owner_read on public.ttk_%I for select to authenticated using ((select ttk_private.role()) = ''owner'')',t);
 end loop;
end $$;
create policy self_read on public.ttk_members for select to authenticated using(user_id=auth.uid() and active);
create policy executor_batches on public.ttk_batches for select to authenticated using(exists(select 1 from public.ttk_videos v where v.batch_id=id and ttk_private.can_read_video(v.id)));
create policy executor_videos on public.ttk_videos for select to authenticated using(ttk_private.can_read_video(id));
create policy executor_missions on public.ttk_missions for select to authenticated using(ttk_private.can_read_video(video_id));
create policy executor_versions on public.ttk_mission_versions for select to authenticated using(approved and ttk_private.can_read_mission(mission_id));
create policy executor_sessions on public.ttk_sessions for select to authenticated using(user_id=auth.uid() and ttk_private.role()='executor');
create policy executor_leases on public.ttk_leases for select to authenticated using(ttk_private.can_read_video(video_id));
create policy executor_artifacts on public.ttk_artifacts for select to authenticated using(ttk_private.can_read_mission(mission_id));
create policy executor_events on public.ttk_events for select to authenticated using(ttk_private.can_read_mission(mission_id));
create policy executor_costs on public.ttk_costs for select to authenticated using(ttk_private.can_read_mission(mission_id));
create policy executor_templates on public.ttk_template_versions for select to authenticated using(approved and ttk_private.role()='executor');
create policy executor_template_list on public.ttk_templates for select to authenticated using(ttk_private.role()='executor' and exists(select 1 from public.ttk_template_versions v where v.template_id=id and v.approved));
create policy executor_proposals on public.ttk_proposals for select to authenticated using(user_id=auth.uid() and ttk_private.role()='executor');
create policy executor_learning on public.ttk_learning_refs for select to authenticated using(ttk_private.can_read_mission(mission_id));
create policy executor_publications on public.ttk_publications for select to authenticated using(ttk_private.can_read_mission(mission_id));

-- Owner-only domain command, all writes audited by immutable approval/event rows.
create function ttk_private.require_owner() returns void language plpgsql security definer set search_path='' as $$
begin if ttk_private.role() is distinct from 'owner' then raise exception 'owner_required'; end if; end $$;
create function ttk_private.require_executor() returns void language plpgsql security definer set search_path='' as $$
begin if ttk_private.role() is distinct from 'executor' then raise exception 'executor_required'; end if; end $$;
revoke all on function ttk_private.require_owner(),ttk_private.require_executor() from public;

create function public.ttk_owner_action(action text, payload jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare result_id uuid; target uuid; template_id uuid; mission_id uuid; new_version uuid; approved_id uuid; decision text; target_kind text;
begin
 perform ttk_private.require_owner();
 case action
 when 'batch' then
  insert into public.ttk_batches(title,objective) values(payload->>'title',payload->>'objective') returning id into result_id;
 when 'video' then
  insert into public.ttk_videos(batch_id,title,priority,assignee) values((payload->>'batch_id')::uuid,payload->>'title',coalesce((payload->>'priority')::int,0),nullif(payload->>'assignee','')::uuid) returning id into result_id;
 when 'template' then
  template_id:=nullif(payload->>'template_id','')::uuid;
  if template_id is null then insert into public.ttk_templates(title) values(payload->>'title') returning id into template_id; end if;
  perform 1 from public.ttk_templates where id=template_id for update;
  insert into public.ttk_template_versions(template_id,version,instructions,variables,criteria)
   values(template_id,coalesce((select max(v.version) from public.ttk_template_versions v where v.template_id=ttk_owner_action.template_id),0)+1,payload->>'instructions',coalesce(payload->'variables','[]'),payload->>'criteria') returning id into result_id;
 when 'mission' then
  target:=(payload->>'video_id')::uuid;
  perform 1 from public.ttk_videos v where v.id=target for update;
  if not exists(select 1 from public.ttk_template_versions where id=(payload->>'template_version_id')::uuid and approved) then raise exception 'template_not_approved'; end if;
  insert into public.ttk_missions(video_id) values(target) on conflict(video_id) do nothing;
  select id into mission_id from public.ttk_missions where video_id=target for update;
  if exists(select 1 from public.ttk_leases where video_id=target and expires_at>clock_timestamp()) then raise exception 'active_lease'; end if;
  insert into public.ttk_mission_versions(mission_id,version,template_version_id,prompt,scope)
  values(mission_id,coalesce((select max(v.version) from public.ttk_mission_versions v where v.mission_id=ttk_owner_action.mission_id),0)+1,(payload->>'template_version_id')::uuid,payload->>'prompt',payload->>'scope') returning id into new_version;
  update public.ttk_missions set current_version=new_version,status='draft',revision=revision+1,final_artifact=null where id=mission_id;
  result_id:=new_version;
 when 'budget' then
  insert into public.ttk_budgets(month,batch_id,currency,amount) values((payload->>'month')::date,nullif(payload->>'batch_id','')::uuid,upper(payload->>'currency'),(payload->>'amount')::numeric)
  on conflict(month,batch_id) do update set amount=excluded.amount where public.ttk_budgets.currency=excluded.currency returning id into result_id;
  if result_id is null then raise exception 'currency_immutable'; end if;
 when 'approve' then
  target:=(payload->>'target_id')::uuid; target_kind:=payload->>'kind'; decision:=payload->>'decision';
  if decision not in ('approved','rejected') then raise exception 'invalid_decision'; end if;
  case target_kind
   when 'batch' then update public.ttk_batches set status=case when decision='approved' then 'approved' else 'draft' end where id=target and status='draft' returning id into result_id;
   when 'template' then update public.ttk_template_versions set approved=true where id=target and not approved and decision='approved' returning id into result_id;
   when 'mission' then
    update public.ttk_mission_versions set approved=true where id=target and not approved and decision='approved' returning id into result_id;
    if result_id is not null then update public.ttk_missions m set status='queued',revision=revision+1 where current_version=target and status='draft' and exists(select 1 from public.ttk_videos v join public.ttk_batches b on b.id=v.batch_id where v.id=m.video_id and b.status='approved'); if not found then raise exception 'batch_not_approved_or_stale_version'; end if; end if;
   when 'publication' then
    select m.id into result_id from public.ttk_missions m where m.final_artifact=target and m.status='review' for update;
    if result_id is not null and decision='rejected' then update public.ttk_missions set status='queued',final_artifact=null,revision=revision+1 where id=result_id; end if;
   when 'proposal' then update public.ttk_proposals set status=decision where id=target and status='pending' returning id into result_id;
   else raise exception 'invalid_approval';
  end case;
  if result_id is null then raise exception 'invalid_or_stale_target'; end if;
  insert into public.ttk_approvals(kind,target_id,decision,owner_id,reason) values(target_kind,target,decision,auth.uid(),coalesce(payload->>'reason','')) returning id into approved_id;
  result_id:=approved_id;
 else raise exception 'unknown_action';
 end case;
 return jsonb_build_object('id',result_id);
end $$;

create function public.ttk_register_session(p_client text,p_execution_id text,p_native boolean default false) returns uuid
language plpgsql security definer set search_path='' as $$
declare sid uuid; begin
 perform ttk_private.require_executor();
 insert into public.ttk_sessions(user_id,client,execution_id,native_session) values(auth.uid(),p_client,p_execution_id,p_native)
 on conflict(user_id,client,execution_id) do update set heartbeat=clock_timestamp() returning id into sid;
 return sid;
end $$;

create function public.ttk_claim(p_session uuid,p_mission uuid default null) returns jsonb
language plpgsql security definer set search_path='' as $$
declare chosen record; reservation public.ttk_leases;
begin
 perform ttk_private.require_executor();
 if not exists(select 1 from public.ttk_sessions where id=p_session and user_id=auth.uid()) then raise exception 'session_forbidden'; end if;
 select m.id as mission_id,m.video_id,m.revision into chosen
 from public.ttk_missions m join public.ttk_videos v on v.id=m.video_id
 join public.ttk_batches b on b.id=v.batch_id join public.ttk_mission_versions mv on mv.id=m.current_version
 join public.ttk_template_versions tv on tv.id=mv.template_version_id
 left join public.ttk_leases l on l.video_id=v.id
 where b.status='approved' and mv.approved and tv.approved and m.status in ('queued','active')
 and (v.assignee is null or v.assignee=auth.uid()) and (p_mission is null or m.id=p_mission)
 and (l.video_id is null or l.expires_at<=clock_timestamp() or l.session_id=p_session)
 order by case when l.session_id=p_session and l.expires_at>clock_timestamp() then 0 else 1 end,v.priority desc,v.created_at
 limit 1 for update of v,m skip locked;
 if not found then return jsonb_build_object('status','unavailable'); end if;
 insert into public.ttk_leases(video_id,mission_id,session_id,expires_at) values(chosen.video_id,chosen.mission_id,p_session,clock_timestamp()+interval '15 minutes')
 on conflict(video_id) do update set session_id=excluded.session_id,expires_at=excluded.expires_at,
 token=case when public.ttk_leases.session_id=excluded.session_id and public.ttk_leases.expires_at>clock_timestamp() then public.ttk_leases.token else public.ttk_leases.token+1 end
 where public.ttk_leases.expires_at<=clock_timestamp() or public.ttk_leases.session_id=p_session returning * into reservation;
 if not found then return jsonb_build_object('status','unavailable'); end if;
 update public.ttk_missions set status='active' where id=chosen.mission_id;
 update public.ttk_sessions set heartbeat=clock_timestamp() where id=p_session;
 return jsonb_build_object('status','ok','mission_id',chosen.mission_id,'revision',chosen.revision,'lease',to_jsonb(reservation));
end $$;

create function ttk_private.lock_lease(p_mission uuid,p_session uuid,p_token bigint,p_revision integer) returns public.ttk_missions
language plpgsql security definer set search_path='' as $$
declare m public.ttk_missions; begin
 perform ttk_private.require_executor();
 select * into m from public.ttk_missions where id=p_mission for update;
 if not found or m.status<>'active' or m.revision<>p_revision then raise exception 'revision_or_state_conflict'; end if;
 if not exists(select 1 from public.ttk_leases l join public.ttk_sessions s on s.id=l.session_id
 join public.ttk_videos v on v.id=l.video_id where l.mission_id=p_mission and s.id=p_session and s.user_id=auth.uid()
 and l.token=p_token and l.expires_at>clock_timestamp() and (v.assignee is null or v.assignee=auth.uid())) then raise exception 'lease_lost'; end if;
 return m;
end $$;
revoke all on function ttk_private.lock_lease(uuid,uuid,bigint,integer) from public;

create function public.ttk_agent_action(action text,p_mission uuid,p_session uuid,p_token bigint,p_revision int,payload jsonb default '{}') returns jsonb
language plpgsql security definer set search_path='' as $$
declare m public.ttk_missions; rid uuid; artifact uuid; existing public.ttk_events; next_revision int; month_key date; batch uuid; lim public.ttk_budgets; est numeric; actual_value numeric; cost_id uuid; object_path text;
begin
 perform ttk_private.require_executor();
 if action in ('checkpoint','submit') then
  select * into existing from public.ttk_events e where e.mission_id=p_mission and e.request_id=(payload->>'request_id')::uuid;
  if found then
   if existing.session_id<>p_session or not exists(select 1 from public.ttk_sessions where id=p_session and user_id=auth.uid()) or existing.evidence->'request' is distinct from payload then raise exception 'idempotency_conflict'; end if;
   return jsonb_build_object('id',existing.id,'revision',existing.revision);
  end if;
 end if;
 m:=ttk_private.lock_lease(p_mission,p_session,p_token,p_revision);
 next_revision:=m.revision;
 case action
 when 'renew' then
  update public.ttk_leases set expires_at=clock_timestamp()+interval '15 minutes' where video_id=m.video_id;
  update public.ttk_sessions set heartbeat=clock_timestamp() where id=p_session;
 when 'release' then
  update public.ttk_leases set expires_at=clock_timestamp() where video_id=m.video_id;
  update public.ttk_missions set status='queued',revision=revision+1 where id=m.id returning revision into next_revision;
 when 'checkpoint','submit' then
  if action='submit' then
   artifact:=(payload->>'artifact_id')::uuid;
   if not exists(select 1 from public.ttk_artifacts where id=artifact and mission_id=m.id and kind='video') then raise exception 'artifact_required'; end if;
   if nullif(payload->>'summary','') is null or payload->'evidence' is null or payload->'evidence'='{}' then raise exception 'validation_required'; end if;
   if exists(select 1 from public.ttk_costs where mission_id=m.id and actual is null) then raise exception 'unsettled_costs'; end if;
   update public.ttk_missions set status='review',final_artifact=artifact where id=m.id;
   update public.ttk_videos set phase='review' where id=m.video_id;
   update public.ttk_leases set expires_at=clock_timestamp() where video_id=m.video_id;
  elsif payload ? 'phase' then update public.ttk_videos set phase=payload->>'phase' where id=m.video_id and payload->>'phase' in ('backlog','script','production','editing','review'); end if;
  update public.ttk_missions set revision=revision+1 where id=m.id returning revision into next_revision;
  insert into public.ttk_events(mission_id,session_id,revision,kind,summary,evidence,next_action,request_id)
  values(m.id,p_session,next_revision,case when action='submit' then 'delivery' else coalesce(payload->>'kind','checkpoint') end,payload->>'summary',jsonb_build_object('request',payload),payload->>'next_action',(payload->>'request_id')::uuid) returning id into rid;
 when 'artifact' then
  object_path:=payload->>'object_key';
  if split_part(object_path,'/',1)<>m.id::text or split_part(object_path,'/',2)<>p_session::text or split_part(object_path,'/',3)<>p_token::text then raise exception 'invalid_object_path'; end if;
  if not exists(select 1 from storage.objects where bucket_id='ttk-production' and name=object_path) then raise exception 'object_missing'; end if;
  insert into public.ttk_artifacts(mission_id,session_id,object_key,sha256,kind,bytes)
   values(m.id,p_session,object_path,payload->>'sha256',payload->>'kind',(payload->>'bytes')::bigint) returning id into rid;
 when 'cost_reserve' then
  month_key:=date_trunc('month',now() at time zone 'UTC')::date;
  select batch_id into batch from public.ttk_videos where id=m.video_id;
  est:=(payload->>'estimate')::numeric;
  if est is null or est<0 then raise exception 'invalid_estimate'; end if;
  perform 1 from public.ttk_budgets where month=month_key and (batch_id is null or batch_id=batch) order by batch_id nulls first for update;
  if (select count(*) from public.ttk_budgets where month=month_key and (batch_id is null or batch_id=batch) and currency=payload->>'currency')<>2 then raise exception 'budgets_missing'; end if;
  for lim in select * from public.ttk_budgets where month=month_key and (batch_id is null or batch_id=batch) loop
   if lim.amount < est+coalesce((select sum(coalesce(actual,estimate)) from public.ttk_costs c where c.month=month_key and (lim.batch_id is null or c.batch_id=lim.batch_id)),0) then raise exception 'budget_exceeded'; end if;
  end loop;
  rid:=(payload->>'request_id')::uuid;
  insert into public.ttk_costs(id,mission_id,session_id,month,batch_id,tool,currency,estimate) values(rid,m.id,p_session,month_key,batch,payload->>'tool',payload->>'currency',est);
 when 'cost_settle' then
  cost_id:=(payload->>'cost_id')::uuid; actual_value:=(payload->>'actual')::numeric;
  if actual_value is null or actual_value<0 then raise exception 'invalid_actual'; end if;
  select month,batch_id into month_key,batch from public.ttk_costs where id=cost_id and mission_id=m.id;
  if not found then raise exception 'cost_missing'; end if;
  perform 1 from public.ttk_budgets where month=month_key and (batch_id is null or batch_id=batch) order by batch_id nulls first for update;
  update public.ttk_costs set actual=actual_value where id=cost_id and mission_id=m.id and (actual is null or actual=actual_value) returning id into rid;
  if not found then raise exception 'cost_conflict'; end if;
 when 'learning' then
  insert into public.ttk_learning_refs(mission_id,path,commit_sha) values(m.id,payload->>'path',payload->>'commit_sha') returning id into rid;
 when 'propose' then
  insert into public.ttk_proposals(user_id,mission_id,kind,title,evidence) values(auth.uid(),m.id,payload->>'kind',payload->>'title',payload->>'evidence') returning id into rid;
 else raise exception 'unknown_action';
 end case;
 return jsonb_build_object('id',rid,'revision',next_revision);
end $$;

-- Publication is external and requires the latest approval on the exact delivery.
create function public.ttk_record_publication(p_mission uuid,p_artifact uuid,p_channel text,p_url text,p_published_at timestamptz) returns uuid
language plpgsql security definer set search_path='' as $$
declare a public.ttk_approvals; m public.ttk_missions; rid uuid; begin
 perform ttk_private.require_executor();
 select * into m from public.ttk_missions where id=p_mission for update;
 if not found or m.final_artifact is distinct from p_artifact or m.status not in ('review','completed') then raise exception 'stale_delivery'; end if;
 if not exists(select 1 from public.ttk_leases l join public.ttk_sessions s on s.id=l.session_id where l.mission_id=m.id and s.user_id=auth.uid()) then raise exception 'executor_forbidden'; end if;
 select * into a from public.ttk_approvals where kind='publication' and target_id=p_artifact order by created_at desc,id desc limit 1;
 if not found or a.decision<>'approved' then raise exception 'publication_not_approved'; end if;
 insert into public.ttk_publications(mission_id,artifact_id,approval_id,channel,url,published_at) values(p_mission,p_artifact,a.id,p_channel,p_url,p_published_at)
 on conflict(mission_id,artifact_id,channel) do nothing returning id into rid;
 if rid is null then select id into rid from public.ttk_publications where mission_id=p_mission and artifact_id=p_artifact and channel=p_channel and url=p_url; if rid is null then raise exception 'publication_conflict'; end if; end if;
 update public.ttk_missions set status='completed',revision=revision+1 where id=m.id and status='review';
 update public.ttk_videos set phase='analysis' where id=m.video_id;
 return rid;
end $$;

revoke all on function public.ttk_owner_action(text,jsonb),public.ttk_register_session(text,text,boolean),public.ttk_claim(uuid,uuid),public.ttk_agent_action(text,uuid,uuid,bigint,int,jsonb),public.ttk_record_publication(uuid,uuid,text,text,timestamptz) from public,anon;
grant execute on function public.ttk_owner_action(text,jsonb),public.ttk_register_session(text,text,boolean),public.ttk_claim(uuid,uuid),public.ttk_agent_action(text,uuid,uuid,bigint,int,jsonb),public.ttk_record_publication(uuid,uuid,text,text,timestamptz) to authenticated;

insert into storage.buckets(id,name,public) values('ttk-production','ttk-production',false);
create function ttk_private.can_upload(p_name text) returns boolean language sql stable security definer set search_path='' as $$
 select coalesce(ttk_private.role()='executor' and exists(select 1 from public.ttk_leases l join public.ttk_sessions s on s.id=l.session_id join public.ttk_missions m on m.id=l.mission_id
 where l.mission_id::text=split_part(p_name,'/',1) and l.session_id::text=split_part(p_name,'/',2)
 and l.token::text=split_part(p_name,'/',3) and l.expires_at>clock_timestamp() and m.status='active' and s.user_id=auth.uid()),false)
$$;
revoke all on function ttk_private.can_upload(text) from public;
grant execute on function ttk_private.can_upload(text) to authenticated;
create policy ttk_artifact_insert on storage.objects for insert to authenticated with check(bucket_id='ttk-production' and ttk_private.can_upload(name));
create policy ttk_artifact_read on storage.objects for select to authenticated using(bucket_id='ttk-production' and (ttk_private.role()='owner' or ttk_private.can_upload(name) or exists(select 1 from public.ttk_artifacts a where a.object_key=name and ttk_private.can_read_mission(a.mission_id))));
alter publication supabase_realtime add table public.ttk_batches,public.ttk_videos,public.ttk_missions,public.ttk_leases,public.ttk_events,public.ttk_sessions,public.ttk_approvals,public.ttk_costs,public.ttk_budgets,public.ttk_artifacts,public.ttk_proposals;
