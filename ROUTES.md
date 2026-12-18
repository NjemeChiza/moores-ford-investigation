# Did the ford take the car out of its way?

**Active historical investigation · B53.** These are reproducible distance and travel-time tests. They cannot tell us who knew a road would be used, what a driver intended, or whether a particular person was at the crossing.

## Result

From the same plausible turn off US 78 to the same estimated home, the ford route is about **4.54 miles**. The five modeled routes by Caruthers Mill range from **6.52 to 7.51 miles**. For the Williams destination the corresponding figures are **4.24** and **6.82 to 7.81**. The shortest model on the mill side uses the Big Springs School road. The route by the ford can still take longer in minutes. At 18 mph locally and 50 on the highway, that model gives 15.1 minutes by the ford and 14.6 by the mill to the home. At 25 and 50 those times are 10.9 and 11.6. No July speed follows.

## The measured drive

The Bureau reset a watch for a reconstruction on August 2. Read the vehicle readings separately from the assigned times. Use [the page index](data/pages.tsv) and [the source inventory](data/archive.json) to check the federal PDF pages below.

| Record | Readings in miles | Test |
| --- | --- | --- |
| E14m:36 | 476.9 yard · 477.2 Williams · 478.7 scene · 489.0 courthouse | The scene lies 1.8 from home and 1.5 from Williams along this path. |
| E14m:40,42 | 499.4 turn · 501.5 junction · 502.1 scene · 505.1 store | Turn to scene 2.7. Continuing through the ford gives 4.5 to the yard or 4.2 to Williams using the first leg in reverse. |
| E14m:43 | 508.1 creek · 508.7 turn · 512.2 Williams · 512.5 yard · 519.3 store | The car passed home en route to Williams. Subtract the 0.3 retrace from 7.1 to get 6.8 from the store to the yard, also 519.3 less 512.5. |

Those last two drives begin at different points. A store-based comparison gives 3.0 back to the scene and 1.8 beyond, or 4.8 against 6.8. The map test below removes the need to place the store. The FBI time check from a different date reaches the scene in 10.1 miles from court, against 10.3 in the reverse reconstruction. E12:592 places 2.6 of the 10.1 after the store. Differences in turns and stopping positions remain possible.

## How to reproduce the map test

Run `python3 route_check.py` in the unzipped research directory. It uses [the digitized points](data/route-points.tsv) and the Python standard library. Each polyline is in order. Coordinates in pixels start at the upper left of the source JPEG. The two sheets use separate scales. Measure each on its own sheet before adding distances. The bridge is represented by a common crossing point across sheets. Stop positions within the approaches can differ.

* [Walton W39, 466 pixels per mile](https://catalog.archives.gov/medialz/census-1950/maps/0019/14-a2-036-01142.jpg) shows the 1939 base. The lower turn is (16276, 2528). The ford is (17389, 2458). The highway to Caruthers Mill reaches the river at (16879, 1582). The alternative northern fork is an optional check on approach length.
* [Oconee O38, 600 pixels per mile](https://catalog.archives.gov/medialz/census-1950/maps/0018/14-a2-035-01078.jpg) shows the 1938 base. Continue from (4350, 5882) to (4522, 5390), the modeled turn after the fill. Trace the local road to the ford at (5483, 6522). Both maps include later census markings.
* The two schools on opposite sides of the river are distinct. The line called `school approach` is in Walton. The line called `school` goes by Big Springs in Oconee. The other four Oconee options take the eastern branch, a track, a turn beyond the school branch or a creek loop. The long loop fits the odometer poorly. This exercise gives it the same distance from the ford as the other candidates. Road condition and actual use are unresolved.

Let D be the local distance from the lower turn to the ford, P the highway distance from that turn to the Oconee turn, L the Oconee path from the latter to the ford, and x the distance back along that path from the ford. Compare D + x with P + L − x. Equality requires x = (P + L − D) / 2, at least 2.79 miles on the tested paths. The two household offsets are inferred from the same Bureau trip. The maps independently test the road system. They do not independently locate either household.

The script tests two challenges. Replace L − x with the straight-line distance from the Oconee turn to the interpolated home. Alternatively reduce P and L by 5%, increase D by 5% and add 0.2 mile to x. The ford retains the mileage advantage under each change separately. These are sensitivity tests with chosen inputs. A different crossing, destination, household position or connection before the modeled turn could require another result.

## What remains of the route allegation

Compare C15:138–139,145,190–191, E15:176, E3:191 and E12:142. Several people questioned the choice. In E12:86–87 the store operator describes regular use of the ford road. E12:137–138,142 support travel on part of the road during the preceding week. E12:105–106 reports a trip toward Monroe earlier on July 25. The driver attributed a request to go on to the Williams home to George Dorsey after leaving US 78. E14m:30,40 record the same source. E15:46 is an observer’s inference.

A particular return road may have been predictable. No verified message specifying it, no person shown to have acted on an observation of the trip into town, and no complete record of the driver’s usual trips has been established here. The distance result weakens the use of mileage alone as evidence of prior agreement. It cannot exclude coordination.
