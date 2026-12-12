-- Somudai: tap_post says no out loud. REVIEW BEFORE PUSHING TO PROD.
--
-- 0001/0003 made tap_post silently do nothing for an unpublished post or an
-- action that has already started. The app then thought the Tap worked until
-- the next refetch. Now tap_post raises an error the app can show in plain
-- words, and useTap rolls the button back:
--
--   post_unavailable  the post doesn't exist or isn't published
--   event_started     the action's start time has passed
--   not_signed_in     no user (anon can't call it anyway; belt and braces)
--
-- Unchanged: tapping a post you already tapped is still a quiet no-op, stances
-- can be tapped any time, and untap_post is untouched.

create or replace function public.tap_post(p_post uuid) returns void
language plpgsql security definer set search_path = public as $$
declare
  v_type post_type;
  v_starts_at timestamptz;
begin
  if auth.uid() is null then
    raise exception 'not_signed_in' using errcode = '42501';
  end if;

  select type, starts_at into v_type, v_starts_at
  from posts
  where id = p_post and is_published;

  if not found then
    raise exception 'post_unavailable'
      using errcode = 'P0001', hint = 'The post does not exist or is not published.';
  end if;

  if v_type = 'action' and v_starts_at <= now() then
    raise exception 'event_started'
      using errcode = 'P0001', hint = 'Actions can only be joined before they start.';
  end if;

  insert into taps (user_id, post_id) values (auth.uid(), p_post)
  on conflict do nothing;
end;
$$;

revoke execute on function public.tap_post(uuid) from public, anon;
grant execute on function public.tap_post(uuid) to authenticated;
