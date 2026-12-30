begin;
do $$
declare
 o uuid:=gen_random_uuid(); e1 uuid:=gen_random_uuid(); e2 uuid:=gen_random_uuid();
 b uuid; v uuid; tv uuid; mv uuid; m uuid; s1 uuid; s2 uuid; c jsonb; c2 jsonb;
 rev int; tok bigint; ev uuid:=gen_random_uuid(); cost uuid:=gen_random_uuid(); a uuid; publication uuid; file_key text;
begin
 insert into ttk_private.allowed_accounts(email,role) values ('qa-owner@example.invalid','owner'),('qa-codex@example.invalid','executor'),('qa-claude@example.invalid','executor');
 insert into auth.users(id,email) values(o,'qa-owner@example.invalid'),(e1,'qa-codex@example.invalid'),(e2,'qa-claude@example.invalid');
 insert into public.ttk_members(user_id,role) values(o,'owner'),(e1,'executor'),(e2,'executor');
 perform set_config('request.jwt.claim.sub',o::text,true);
 b:=(public.ttk_owner_action('batch','{"title":"QA - test rollback","objective":"Homologation fixture"}')->>'id')::uuid;
 v:=(public.ttk_owner_action('video',jsonb_build_object('batch_id',b,'title','QA fixture'))->>'id')::uuid;
 tv:=(public.ttk_owner_action('template','{"title":"QA","instructions":"test","criteria":"test"}')->>'id')::uuid;
 perform set_config('request.jwt.claim.sub',e1::text,true);
 s1:=public.ttk_register_session('codex','qa-1');
 begin
  perform public.ttk_owner_action('approve',jsonb_build_object('kind','template','target_id',tv,'decision','approved'));
  raise exception 'agent approved template';
 exception when others then if sqlerrm<>'owner_required' then raise; end if; end;
 perform set_config('request.jwt.claim.sub',o::text,true);
 begin
  perform public.ttk_owner_action('mission',jsonb_build_object('video_id',v,'template_version_id',tv,'prompt','test','scope','test'));
  raise exception 'unapproved template accepted';
 exception when others then if sqlerrm<>'template_not_approved' then raise; end if; end;
 perform public.ttk_owner_action('approve',jsonb_build_object('kind','batch','target_id',b,'decision','approved'));
 perform public.ttk_owner_action('approve',jsonb_build_object('kind','template','target_id',tv,'decision','approved'));
 mv:=(public.ttk_owner_action('mission',jsonb_build_object('video_id',v,'template_version_id',tv,'prompt','test','scope','test'))->>'id')::uuid;
 select id into m from public.ttk_missions where video_id=v;
 perform set_config('request.jwt.claim.sub',e1::text,true);
 c:=public.ttk_claim(s1,m); if c->>'status'<>'unavailable' then raise exception 'unapproved mission claimed'; end if;
 perform set_config('request.jwt.claim.sub',o::text,true);
 perform public.ttk_owner_action('approve',jsonb_build_object('kind','mission','target_id',mv,'decision','approved'));
 perform public.ttk_owner_action('budget',jsonb_build_object('month',date_trunc('month',now() at time zone 'UTC')::date,'currency','BRL','amount',100));
 perform public.ttk_owner_action('budget',jsonb_build_object('month',date_trunc('month',now() at time zone 'UTC')::date,'batch_id',b,'currency','BRL','amount',10));
 perform set_config('request.jwt.claim.sub',e1::text,true);
 c:=public.ttk_claim(s1,m); if c->>'status'<>'ok' then raise exception 'claim failed'; end if;
 rev:=(c->>'revision')::int; tok:=(c->'lease'->>'token')::bigint;
 perform public.ttk_agent_action('cost_reserve',m,s1,tok,rev,jsonb_build_object('estimate',8,'currency','BRL','tool','QA','request_id',cost));
 perform public.ttk_agent_action('cost_settle',m,s1,tok,rev,jsonb_build_object('actual',7,'cost_id',cost));
 perform public.ttk_agent_action('checkpoint',m,s1,tok,rev,jsonb_build_object('request_id',ev,'summary','test','next_action','resume'));
 c:=public.ttk_agent_action('checkpoint',m,s1,tok,rev,jsonb_build_object('request_id',ev,'summary','test','next_action','resume'));
 if (c->>'revision')::int<>rev+1 then raise exception 'checkpoint retry failed'; end if;
 perform set_config('request.jwt.claim.sub',e2::text,true);
 s2:=public.ttk_register_session('claude','qa-2');
 c2:=public.ttk_claim(s2,m); if c2->>'status'<>'unavailable' then raise exception 'double reservation'; end if;
 update public.ttk_leases set expires_at=clock_timestamp()-interval '1 second' where video_id=v;
 c2:=public.ttk_claim(s2,m); if c2->>'status'<>'ok' or (c2->'lease'->>'token')::bigint<=tok then raise exception 'takeover failed'; end if;
 rev:=(c2->>'revision')::int; tok:=(c2->'lease'->>'token')::bigint;
 file_key:=m::text||'/'||s2::text||'/'||tok::text||'/qa.mp4';
 if not ttk_private.can_upload(file_key) then raise exception 'storage scope denied'; end if;
 insert into storage.objects(bucket_id,name) values('ttk-production',file_key);
 a:=(public.ttk_agent_action('artifact',m,s2,tok,rev,jsonb_build_object('object_key',file_key,'sha256',repeat('a',64),'kind','video','bytes',0))->>'id')::uuid;
 perform public.ttk_agent_action('submit',m,s2,tok,rev,jsonb_build_object('request_id',gen_random_uuid(),'artifact_id',a,'summary','synthetic delivery','evidence',jsonb_build_object('fixture',true),'next_action','owner review'));
 begin
  perform public.ttk_record_publication(m,a,'qa','https://example.invalid/qa',now());
  raise exception 'unapproved publication accepted';
 exception when others then if sqlerrm<>'publication_not_approved' then raise; end if; end;
 perform set_config('request.jwt.claim.sub',o::text,true);
 perform public.ttk_owner_action('approve',jsonb_build_object('kind','publication','target_id',a,'decision','approved'));
 perform set_config('request.jwt.claim.sub',e2::text,true);
 publication:=public.ttk_record_publication(m,a,'qa','https://example.invalid/qa',now());
 perform public.ttk_record_metric(publication,now(),'qa fixture','{"views":0}');
 if not exists(select 1 from public.ttk_missions where id=m and status='completed') then raise exception 'not completed'; end if;
 if not exists(select 1 from public.ttk_metrics where publication_id=publication) then raise exception 'metric missing'; end if;
end $$;
rollback;
