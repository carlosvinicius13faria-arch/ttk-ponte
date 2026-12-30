create table public.ttk_workspace_pages (
 id uuid primary key default gen_random_uuid(),
 parent_id uuid references public.ttk_workspace_pages(id),
 title text not null check(length(trim(title)) between 1 and 200),
 icon text not null default '📄',
 created_by uuid not null references public.ttk_members(user_id),
 batch_id uuid references public.ttk_batches,
 video_id uuid references public.ttk_videos,
 mission_id uuid references public.ttk_missions,
 archived boolean not null default false,
 revision integer not null default 1,
 created_at timestamptz not null default now(), updated_at timestamptz not null default now(),
 check(parent_id is distinct from id)
);
create table public.ttk_workspace_blocks (
 id uuid primary key default gen_random_uuid(),
 page_id uuid not null references public.ttk_workspace_pages(id),
 position integer not null,
 type text not null check(type in ('paragraph','heading','todo','bullet','quote','callout','divider','code','table','calendar','link','image')),
 content jsonb not null default '{}',
 revision integer not null default 1,
 created_by uuid not null references public.ttk_members(user_id),
 created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create index ttk_workspace_blocks_page on public.ttk_workspace_blocks(page_id,position,id);
create table public.ttk_workspace_mentions (
 block_id uuid not null references public.ttk_workspace_blocks(id) on delete cascade,
 user_id uuid not null references public.ttk_members(user_id),
 created_at timestamptz not null default now(),
 primary key(block_id,user_id)
);
create table public.ttk_workspace_rows (
 id uuid primary key default gen_random_uuid(),
 block_id uuid not null references public.ttk_workspace_blocks(id) on delete cascade,
 title text not null default '',
 status text not null default 'backlog' check(status in ('backlog','active','review','completed')),
 due_date date, assignee uuid references public.ttk_members(user_id),
 page_id uuid references public.ttk_workspace_pages(id),
 properties jsonb not null default '{}',
 revision integer not null default 1,
 created_at timestamptz not null default now(), updated_at timestamptz not null default now()
);
create index ttk_workspace_rows_block on public.ttk_workspace_rows(block_id,due_date);
create index ttk_workspace_mentions_user on public.ttk_workspace_mentions(user_id);
create table public.ttk_workspace_events (
 id uuid primary key default gen_random_uuid(), page_id uuid not null references public.ttk_workspace_pages(id),
 user_id uuid not null references public.ttk_members(user_id), action text not null, object_id uuid,
 created_at timestamptz not null default now()
);
create function ttk_private.workspace_access(p_page uuid) returns boolean language sql stable security definer set search_path='' as $$
 select coalesce(ttk_private.role()='owner' or (ttk_private.role()='executor' and exists(
 select 1 from public.ttk_workspace_pages p where p.id=p_page and not p.archived and
 (p.created_by=auth.uid() or (p.mission_id is not null and ttk_private.can_read_mission(p.mission_id)) or exists(select 1 from public.ttk_workspace_blocks b join public.ttk_workspace_mentions x on x.block_id=b.id where b.page_id=p.id and x.user_id=auth.uid())))),false)
$$;
revoke all on function ttk_private.workspace_access(uuid) from public,anon;
grant execute on function ttk_private.workspace_access(uuid) to authenticated;
do $$ declare t text; begin
 foreach t in array array['pages','blocks','mentions','rows','events'] loop
  execute format('alter table public.ttk_workspace_%I enable row level security',t);
  execute format('revoke all on public.ttk_workspace_%I from public,anon,authenticated',t);
  execute format('grant select on public.ttk_workspace_%I to authenticated',t);
 end loop;
end $$;
create policy ttk_workspace_page_read on public.ttk_workspace_pages for select to authenticated using(ttk_private.workspace_access(id));
create policy ttk_workspace_block_read on public.ttk_workspace_blocks for select to authenticated using(ttk_private.workspace_access(page_id));
create policy ttk_workspace_mention_read on public.ttk_workspace_mentions for select to authenticated using(exists(select 1 from public.ttk_workspace_blocks b where b.id=block_id and ttk_private.workspace_access(b.page_id)));
create policy ttk_workspace_row_read on public.ttk_workspace_rows for select to authenticated using(exists(select 1 from public.ttk_workspace_blocks b where b.id=block_id and ttk_private.workspace_access(b.page_id)));
create policy ttk_workspace_event_read on public.ttk_workspace_events for select to authenticated using(ttk_private.workspace_access(page_id));

-- Directory names are supplied by the approved account, only active members can resolve them.
create function ttk_private.workspace_directory() returns table(user_id uuid,label text,role text) language sql stable security definer set search_path='' as $$
 select m.user_id,coalesce(nullif(u.raw_user_meta_data->>'display_name',''),split_part(u.email,'@',1)),m.role
 from public.ttk_members m join auth.users u on u.id=m.user_id
 where m.active and ttk_private.role() in ('owner','executor') order by 2
$$;
revoke all on function ttk_private.workspace_directory() from public,anon;
grant execute on function ttk_private.workspace_directory() to authenticated;
create function public.ttk_workspace_directory() returns table(user_id uuid,label text,role text) language sql stable security invoker set search_path='' as $$ select * from ttk_private.workspace_directory() $$;
revoke all on function public.ttk_workspace_directory() from public,anon;
grant execute on function public.ttk_workspace_directory() to authenticated;

create function ttk_private.workspace_action(p_action text,p_payload jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
declare page_key uuid; object_key uuid; block_key uuid; parent_key uuid; ver int; result jsonb; action_type text; mentions jsonb;
begin
 if ttk_private.role() not in ('owner','executor') or ttk_private.role() is null then raise exception 'workspace_forbidden'; end if;
 if p_action='create_page' then
  parent_key:=nullif(p_payload->>'parent_id','')::uuid;
  if parent_key is not null and not ttk_private.workspace_access(parent_key) then raise exception 'parent_forbidden'; end if;
  if ttk_private.role()='executor' and ((p_payload->>'batch_id') is not null or (p_payload->>'video_id') is not null or (p_payload->>'mission_id') is not null) then
   if not ttk_private.can_read_mission(nullif(p_payload->>'mission_id','')::uuid) then raise exception 'relation_forbidden'; end if;
  end if;
  insert into public.ttk_workspace_pages(title,icon,parent_id,created_by,batch_id,video_id,mission_id)
  values(p_payload->>'title',coalesce(p_payload->>'icon','📄'),parent_key,auth.uid(),nullif(p_payload->>'batch_id','')::uuid,nullif(p_payload->>'video_id','')::uuid,nullif(p_payload->>'mission_id','')::uuid)
  returning id,revision into page_key,ver;
  object_key:=page_key;
 elsif p_action in ('update_page','archive_page') then
  page_key:=(p_payload->>'id')::uuid;
  if not ttk_private.workspace_access(page_key) then raise exception 'page_forbidden'; end if;
  if p_action='archive_page' and ttk_private.role()<>'owner' then raise exception 'owner_required'; end if;
  update public.ttk_workspace_pages set title=coalesce(p_payload->>'title',title),icon=coalesce(p_payload->>'icon',icon),archived=case when p_action='archive_page' then coalesce((p_payload->>'archived')::boolean,true) else archived end,
   batch_id=case when p_payload?'batch_id' and ttk_private.role()='owner' then nullif(p_payload->>'batch_id','')::uuid else batch_id end,
   video_id=case when p_payload?'video_id' and ttk_private.role()='owner' then nullif(p_payload->>'video_id','')::uuid else video_id end,
   mission_id=case when p_payload?'mission_id' and ttk_private.role()='owner' then nullif(p_payload->>'mission_id','')::uuid else mission_id end,
   revision=revision+1,updated_at=now()
  where id=page_key and revision=(p_payload->>'revision')::int returning id,revision into object_key,ver;
 elsif p_action='add_block' then
  page_key:=(p_payload->>'page_id')::uuid;
  if not ttk_private.workspace_access(page_key) then raise exception 'page_forbidden'; end if;
  perform 1 from public.ttk_workspace_pages where id=page_key and not archived for update;
  if not found then raise exception 'page_archived'; end if;
  insert into public.ttk_workspace_blocks(page_id,position,type,content,created_by)
  values(page_key,coalesce((select max(position) from public.ttk_workspace_blocks where page_id=page_key),0)+1,p_payload->>'type',coalesce(p_payload->'content','{}'),auth.uid())
  returning id,revision into object_key,ver;
 elsif p_action in ('update_block','delete_block') then
  block_key:=(p_payload->>'id')::uuid;
  select page_id into page_key from public.ttk_workspace_blocks where id=block_key;
  if not ttk_private.workspace_access(page_key) then raise exception 'block_forbidden'; end if;
  if p_action='delete_block' then
   delete from public.ttk_workspace_blocks where id=block_key and revision=(p_payload->>'revision')::int returning id,revision into object_key,ver;
  else
   update public.ttk_workspace_blocks set type=coalesce(p_payload->>'type',type),content=coalesce(p_payload->'content',content),position=coalesce((p_payload->>'position')::int,position),revision=revision+1,updated_at=now()
    where id=block_key and revision=(p_payload->>'revision')::int returning id,revision into object_key,ver;
   if object_key is not null and p_payload?'mentions' then
    delete from public.ttk_workspace_mentions where block_id=block_key;
    insert into public.ttk_workspace_mentions(block_id,user_id)
    select block_key,m.user_id from public.ttk_members m where m.active and m.user_id::text in(select jsonb_array_elements_text(p_payload->'mentions'));
   end if;
  end if;
 elsif p_action='add_row' then
  block_key:=(p_payload->>'block_id')::uuid;
  select page_id into page_key from public.ttk_workspace_blocks where id=block_key and type in ('table','calendar');
  if not ttk_private.workspace_access(page_key) then raise exception 'database_forbidden'; end if;
  insert into public.ttk_workspace_rows(block_id,title) values(block_key,coalesce(p_payload->>'title','Novo item')) returning id,revision into object_key,ver;
 elsif p_action in ('update_row','delete_row') then
  select b.page_id into page_key from public.ttk_workspace_rows r join public.ttk_workspace_blocks b on b.id=r.block_id where r.id=(p_payload->>'id')::uuid;
  if not ttk_private.workspace_access(page_key) then raise exception 'row_forbidden'; end if;
  if p_action='delete_row' then
   delete from public.ttk_workspace_rows where id=(p_payload->>'id')::uuid and revision=(p_payload->>'revision')::int returning id,revision into object_key,ver;
  else
   if p_payload?'page_id' and nullif(p_payload->>'page_id','') is not null and not ttk_private.workspace_access((p_payload->>'page_id')::uuid) then raise exception 'linked_page_forbidden'; end if;
   update public.ttk_workspace_rows set title=coalesce(p_payload->>'title',title),status=coalesce(p_payload->>'status',status),
    due_date=case when p_payload?'due_date' then nullif(p_payload->>'due_date','')::date else due_date end,
    assignee=case when p_payload?'assignee' then nullif(p_payload->>'assignee','')::uuid else assignee end,
    page_id=case when p_payload?'page_id' then nullif(p_payload->>'page_id','')::uuid else page_id end,
    properties=coalesce(p_payload->'properties',properties),revision=revision+1,updated_at=now()
   where id=(p_payload->>'id')::uuid and revision=(p_payload->>'revision')::int returning id,revision into object_key,ver;
  end if;
 else raise exception 'unknown_workspace_action';
 end if;
 if object_key is null then raise exception 'workspace_revision_conflict'; end if;
 insert into public.ttk_workspace_events(page_id,user_id,action,object_id) values(page_key,auth.uid(),p_action,object_key);
 return jsonb_build_object('id',object_key,'revision',ver);
end $$;
revoke all on function ttk_private.workspace_action(text,jsonb) from public,anon;
grant execute on function ttk_private.workspace_action(text,jsonb) to authenticated;
create function public.ttk_workspace_action(p_action text,p_payload jsonb) returns jsonb language sql security invoker set search_path='' as $$ select ttk_private.workspace_action(p_action,p_payload) $$;
revoke all on function public.ttk_workspace_action(text,jsonb) from public,anon;
grant execute on function public.ttk_workspace_action(text,jsonb) to authenticated;
alter publication supabase_realtime add table public.ttk_workspace_pages,public.ttk_workspace_blocks,public.ttk_workspace_mentions,public.ttk_workspace_rows;
