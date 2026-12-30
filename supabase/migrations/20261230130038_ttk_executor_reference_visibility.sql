alter policy executor_batches on public.ttk_batches using(exists(select 1 from public.ttk_videos v where v.batch_id=ttk_batches.id and ttk_private.can_read_video(v.id)));
alter policy executor_template_list on public.ttk_templates using(ttk_private.role()='executor' and exists(select 1 from public.ttk_template_versions v where v.template_id=ttk_templates.id and v.approved));
