-- Server-side bbox filter for the permit corridor.
--
-- PostgREST's query-string API can't express a PostGIS spatial predicate, so we
-- expose this function and call it from map.js via POST /rest/v1/rpc/roads_in_bbox.
--
-- Returns each matching segment's geometry as GeoJSON (jsonb), so the client can
-- read .coordinates directly — same shape PostgREST already returns for `geom`.
--
-- Run this once in the Supabase SQL editor (Database → SQL editor), then grant
-- execute to the anon role (last statement) so the public key can call it.

create or replace function public.roads_in_bbox(
    ref     text,
    min_lat double precision,
    min_lng double precision,
    max_lat double precision,
    max_lng double precision
)
returns table (geom jsonb)
language sql
stable
as $$
    select st_asgeojson(rs.geom)::jsonb as geom
    from public.road_segments rs
    where rs.road_ref = ref
      and st_intersects(
            rs.geom,
            st_makeenvelope(min_lng, min_lat, max_lng, max_lat, 4326)
          )
$$;

-- Allow the public anon key (used by the browser) to call the function.
grant execute on function public.roads_in_bbox(
    text, double precision, double precision, double precision, double precision
) to anon;
