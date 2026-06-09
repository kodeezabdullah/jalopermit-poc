-- Permit #26041398 route as a single clean GeoJSON geometry.
--
-- Fixes two problems in the previous get_permit_route:
--   1. Stray out-of-scope branches (St. Joseph / Topeka) — each road is now
--      CLIPPED to the permit corridor bbox, so only the permitted stretch is
--      returned.
--   2. Doubled / parallel carriageways — ST_LineMerge alone does NOT remove a
--      separate parallel carriageway (the two directions never share a vertex,
--      so they stay as distinct lines). Instead we merge, then ST_Dump the
--      result and keep only the LONGEST connected part per road. That yields
--      exactly one representative line per road — no doubling.
--
-- The permitted roads, in order (KSDOT permit #26041398, page 2):
--   I-70  CO Line -> Exit 295
--   US-77 Exit 295 -> US-24
--   US-24 Tuttle Creek / Manhattan -> US-75
--   US-75 -> US-36
--   US-36 -> MO Line
--
-- Returns a GeoJSON geometry (MultiLineString) — same shape map.js already
-- draws. Apply this in the Supabase SQL editor, then it overrides the old
-- function (same name/signature). anon already has execute via the grant below.

create or replace function public.get_permit_route()
returns jsonb
language sql
stable
as $$
    with corridor(road_ref, ord, bbox) as (
        values
            -- bbox = ST_MakeEnvelope(min_lng, min_lat, max_lng, max_lat, 4326)
            ('I 70',  1, st_makeenvelope(-102.10, 38.80, -96.70, 39.40, 4326)),
            ('US 77', 2, st_makeenvelope(-97.70,  38.80, -96.40, 39.35, 4326)),
            ('US 24', 3, st_makeenvelope(-96.90,  39.05, -95.55, 39.50, 4326)),
            ('US 75', 4, st_makeenvelope(-95.85,  39.05, -95.55, 39.90, 4326)),
            ('US 36', 5, st_makeenvelope(-96.20,  39.70, -94.85, 40.05, 4326))
    ),
    merged as (
        select
            c.ord,
            -- Merge the road's clipped segments, then split into connected
            -- parts so we can pick just one.
            st_linemerge(
                st_collect(
                    st_intersection(rs.geom, c.bbox)
                )
            ) as geom
        from corridor c
        join public.road_segments rs
          on rs.road_ref = c.road_ref
         and st_intersects(rs.geom, c.bbox)
        group by c.ord
    ),
    parts as (
        -- Explode each merged geometry into its individual LineString parts.
        select m.ord, (st_dump(m.geom)).geom as part
        from merged m
    ),
    longest as (
        -- Keep only the longest part per road (one carriageway, no doubling).
        select distinct on (ord)
               ord, part
        from parts
        order by ord, st_length(part) desc
    )
    select st_asgeojson(
               st_collect(part order by ord)
           )::jsonb
    from longest;
$$;

grant execute on function public.get_permit_route() to anon;
