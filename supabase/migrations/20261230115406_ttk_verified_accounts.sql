create table ttk_private.allowed_accounts (
 email text primary key check(email=lower(email)), role text not null check(role in ('owner','executor')), active boolean not null default true
);
revoke all on ttk_private.allowed_accounts from public,anon,authenticated;
create function ttk_private.sync_member() returns trigger language plpgsql security definer set search_path='' as $$
declare account_role text; begin
 if new.email_confirmed_at is not null then
  select role into account_role from ttk_private.allowed_accounts where email=lower(new.email) and active;
  if account_role is not null then
   insert into public.ttk_members(user_id,role,active) values(new.id,account_role,true)
   on conflict(user_id) do update set role=excluded.role,active=true;
  elsif tg_op='UPDATE' and new.email is distinct from old.email then
   update public.ttk_members set active=false where user_id=new.id;
  end if;
 end if;
 return new;
end $$;
revoke all on function ttk_private.sync_member() from public,anon,authenticated;
create trigger ttk_confirmed_account after insert or update of email,email_confirmed_at on auth.users for each row execute function ttk_private.sync_member();
create function public.ttk_authorize_executor(p_email text,p_active boolean default true) returns void language plpgsql security definer set search_path='' as $$
begin
 perform ttk_private.require_owner();
 if lower(trim(p_email)) !~ '^[^@[:space:]]+@[^@[:space:]]+$' then raise exception 'invalid_email'; end if;
 if exists(select 1 from ttk_private.allowed_accounts where email=lower(trim(p_email)) and role='owner') then raise exception 'owner_account'; end if;
 insert into ttk_private.allowed_accounts(email,role,active) values(lower(trim(p_email)),'executor',p_active)
 on conflict(email) do update set active=excluded.active;
 insert into public.ttk_members(user_id,role,active) select id,'executor',p_active from auth.users where lower(email)=lower(trim(p_email)) and email_confirmed_at is not null
 on conflict(user_id) do update set active=excluded.active where public.ttk_members.role='executor';
end $$;
revoke all on function public.ttk_authorize_executor(text,boolean) from public,anon;
grant execute on function public.ttk_authorize_executor(text,boolean) to authenticated;
