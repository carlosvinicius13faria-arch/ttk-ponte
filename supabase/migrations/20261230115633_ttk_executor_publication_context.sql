create policy executor_approval_read on public.ttk_approvals for select to authenticated using(
 ttk_private.role()='executor' and (
 (kind='publication' and exists(select 1 from public.ttk_artifacts a where a.id=target_id and ttk_private.can_read_mission(a.mission_id)))
 or (kind='mission' and exists(select 1 from public.ttk_mission_versions v where v.id=target_id and ttk_private.can_read_mission(v.mission_id)))
 ));
create policy executor_metrics_read on public.ttk_metrics for select to authenticated using(exists(select 1 from public.ttk_publications p where p.id=publication_id and ttk_private.can_read_mission(p.mission_id)));
create function ttk_private.record_metric(p_publication uuid,p_observed_at timestamptz,p_source text,p_values jsonb) returns uuid language plpgsql security definer set search_path='' as $$
declare rid uuid; begin
 perform ttk_private.require_executor();
 if not exists(select 1 from public.ttk_publications where id=p_publication and ttk_private.can_read_mission(mission_id)) then raise exception 'publication_forbidden'; end if;
 if p_source='' or jsonb_typeof(p_values)<>'object' then raise exception 'invalid_metric'; end if;
 insert into public.ttk_metrics(publication_id,observed_at,source,values) values(p_publication,p_observed_at,p_source,p_values) returning id into rid;
 return rid;
end $$;
revoke all on function ttk_private.record_metric(uuid,timestamptz,text,jsonb) from public,anon;
grant execute on function ttk_private.record_metric(uuid,timestamptz,text,jsonb) to authenticated;
create function public.ttk_record_metric(p_publication uuid,p_observed_at timestamptz,p_source text,p_values jsonb) returns uuid language sql security invoker set search_path='' as $$ select ttk_private.record_metric(p_publication,p_observed_at,p_source,p_values) $$;
revoke all on function public.ttk_record_metric(uuid,timestamptz,text,jsonb) from public,anon;
grant execute on function public.ttk_record_metric(uuid,timestamptz,text,jsonb) to authenticated;
