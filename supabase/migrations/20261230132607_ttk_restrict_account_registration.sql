create function ttk_private.restrict_auth_accounts() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if new.email is null or not exists(select 1 from ttk_private.allowed_accounts where email=lower(new.email) and active) then
  raise exception 'account_not_authorized';
 end if;
 return new;
end $$;
revoke all on function ttk_private.restrict_auth_accounts() from public,anon,authenticated;
create trigger ttk_restrict_auth_account before insert on auth.users for each row execute function ttk_private.restrict_auth_accounts();
