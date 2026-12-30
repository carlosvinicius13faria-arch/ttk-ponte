create or replace function public.ttk_owner_action(action text, payload jsonb) returns jsonb language plpgsql security definer set search_path='' as $$
<<owner_command>>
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
   values(template_id,coalesce((select max(v.version) from public.ttk_template_versions v where v.template_id=owner_command.template_id),0)+1,payload->>'instructions',coalesce(payload->'variables','[]'),payload->>'criteria') returning id into result_id;
 when 'mission' then
  target:=(payload->>'video_id')::uuid;
  perform 1 from public.ttk_videos v where v.id=target for update;
  if not exists(select 1 from public.ttk_template_versions where id=(payload->>'template_version_id')::uuid and approved) then raise exception 'template_not_approved'; end if;
  insert into public.ttk_missions(video_id) values(target) on conflict(video_id) do nothing;
  select id into mission_id from public.ttk_missions where video_id=target for update;
  if exists(select 1 from public.ttk_leases where video_id=target and expires_at>clock_timestamp()) then raise exception 'active_lease'; end if;
  insert into public.ttk_mission_versions(mission_id,version,template_version_id,prompt,scope)
  values(mission_id,coalesce((select max(v.version) from public.ttk_mission_versions v where v.mission_id=owner_command.mission_id),0)+1,(payload->>'template_version_id')::uuid,payload->>'prompt',payload->>'scope') returning id into new_version;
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
