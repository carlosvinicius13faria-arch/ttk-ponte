begin;
do $$
declare o uuid:=gen_random_uuid(); e1 uuid:=gen_random_uuid(); e2 uuid:=gen_random_uuid(); b uuid; v uuid; tv uuid; mv uuid; m uuid; s1 uuid; s2 uuid; c jsonb; c2 jsonb; rev int; tok bigint;
begin
insert into ttk_private.allowed_accounts(email,role) values ('ttk-owner-test@example.invalid','owner'),('ttk-worker1-test@example.invalid','executor'),('ttk-worker2-test@example.invalid','executor');
insert into auth.users(id,email) values(o,'ttk-owner-test@example.invalid'),(e1,'ttk-worker1-test@example.invalid'),(e2,'ttk-worker2-test@example.invalid');
insert into public.ttk_members(user_id,role) values(o,'owner'),(e1,'executor'),(e2,'executor');
perform set_config('request.jwt.claim.sub',o::text,true);
b:=(public.ttk_owner_action('batch','{"title":"test","objective":"test"}')->>'id')::uuid;
perform public.ttk_owner_action('approve',jsonb_build_object('kind','batch','target_id',b,'decision','approved'));
v:=(public.ttk_owner_action('video',jsonb_build_object('batch_id',b,'title','test'))->>'id')::uuid;
tv:=(public.ttk_owner_action('template','{"title":"test","instructions":"test","criteria":"test"}')->>'id')::uuid;
perform public.ttk_owner_action('approve',jsonb_build_object('kind','template','target_id',tv,'decision','approved'));
mv:=(public.ttk_owner_action('mission',jsonb_build_object('video_id',v,'template_version_id',tv,'prompt','test','scope','test'))->>'id')::uuid;
perform public.ttk_owner_action('approve',jsonb_build_object('kind','mission','target_id',mv,'decision','approved'));
select id into m from public.ttk_missions where video_id=v;
perform set_config('request.jwt.claim.sub',e1::text,true);
s1:=public.ttk_register_session('codex','test1');
c:=public.ttk_claim(s1,m);
if c->>'status'<>'ok' then raise exception 'claim failed'; end if;
rev:=(c->>'revision')::int; tok:=(c->'lease'->>'token')::bigint;
begin perform public.ttk_agent_action('cost_reserve',m,s1,tok,rev,jsonb_build_object('estimate',1,'currency','BRL','tool','test','request_id',gen_random_uuid())); raise exception 'unbudgeted expense'; exception when others then if sqlerrm<>'budgets_missing' then raise; end if; end;
perform set_config('request.jwt.claim.sub',o::text,true);
perform public.ttk_owner_action('budget',jsonb_build_object('month',date_trunc('month',now() at time zone 'UTC')::date,'currency','BRL','amount',100));
perform public.ttk_owner_action('budget',jsonb_build_object('month',date_trunc('month',now() at time zone 'UTC')::date,'batch_id',b,'currency','BRL','amount',10));
perform set_config('request.jwt.claim.sub',e1::text,true);
perform public.ttk_agent_action('cost_reserve',m,s1,tok,rev,jsonb_build_object('estimate',8,'currency','BRL','tool','test','request_id',gen_random_uuid()));
begin perform public.ttk_agent_action('cost_reserve',m,s1,tok,rev,jsonb_build_object('estimate',3,'currency','BRL','tool','test','request_id',gen_random_uuid())); raise exception 'overbudget expense'; exception when others then if sqlerrm<>'budget_exceeded' then raise; end if; end;
perform public.ttk_agent_action('checkpoint',m,s1,tok,rev,jsonb_build_object('request_id',gen_random_uuid(),'summary','test','next_action','next'));
perform set_config('request.jwt.claim.sub',e2::text,true);
s2:=public.ttk_register_session('claude','test2');
c2:=public.ttk_claim(s2,m);
if c2->>'status'<>'unavailable' then raise exception 'double reserve'; end if;
update public.ttk_leases set expires_at=clock_timestamp()-interval '1 second' where video_id=v;
c2:=public.ttk_claim(s2,m);
if c2->>'status'<>'ok' or (c2->'lease'->>'token')::bigint<=tok then raise exception 'takeover failed'; end if;
perform set_config('request.jwt.claim.sub',e1::text,true);
begin
 perform public.ttk_agent_action('renew',m,s1,tok,rev+1,'{}');
 raise exception 'old token accepted';
exception when others then
 if sqlerrm not in ('lease_lost','revision_or_state_conflict') then raise; end if;
end;
end $$;
rollback;
