# Pord report: massive-intent

Do not switch. No cheaper candidate passed the held-out comparison.

Eval suite: massive-intent-en-hi-v1. Held-out examples: 5948.
Price table date: 2026-12-20. USD/INR: 92.23.

## Candidates

- baseline: quality 0.879 (95% interval 0.871 to 0.888), n=5948, must-pass 0.879, cost INR 18.4321/1k, latency p50 479.0 ms
  - en: 0.885 on 2974 examples (0.874 to 0.897)
  - hi: 0.873 on 2974 examples (0.862 to 0.884)
  - classification accuracy 0.879 on 5948 labelled examples
    - alarm_query: precision 1.000, recall 0.926, support 68
    - alarm_remove: precision 0.932, recall 0.976, support 42
    - alarm_set: precision 0.837, recall 1.000, support 82
    - audio_volume_down: precision 0.917, recall 1.000, support 22
    - audio_volume_mute: precision 0.936, recall 0.922, support 64
    - audio_volume_other: precision 0.769, recall 0.833, support 12
    - audio_volume_up: precision 0.917, recall 0.846, support 26
    - calendar_query: precision 0.772, recall 0.821, support 252
    - calendar_remove: precision 0.917, recall 0.993, support 134
    - calendar_set: precision 0.952, recall 0.895, support 418
    - cooking_recipe: precision 0.959, recall 0.806, support 144
    - datetime_convert: precision 0.960, recall 0.800, support 30
    - datetime_query: precision 0.925, recall 0.977, support 176
    - email_addcontact: precision 0.516, recall 0.667, support 24
    - email_query: precision 0.974, recall 0.945, support 238
    - email_querycontact: precision 0.738, recall 0.865, support 52
    - email_sendemail: precision 0.959, recall 0.917, support 228
    - general_greet: precision 0.333, recall 1.000, support 2
    - general_joke: precision 1.000, recall 0.974, support 38
    - general_quirky: precision 0.819, recall 0.468, support 338
    - iot_cleaning: precision 0.941, recall 0.923, support 52
    - iot_coffee: precision 0.986, recall 0.986, support 72
    - iot_hue_lightchange: precision 0.957, recall 0.917, support 72
    - iot_hue_lightdim: precision 0.816, recall 0.952, support 42
    - iot_hue_lightoff: precision 0.976, recall 0.942, support 86
    - iot_hue_lighton: precision 0.400, recall 1.000, support 6
    - iot_hue_lightup: precision 1.000, recall 0.815, support 54
    - iot_wemo_off: precision 0.944, recall 0.944, support 36
    - iot_wemo_on: precision 0.947, recall 0.900, support 20
    - lists_createoradd: precision 0.812, recall 0.885, support 78
    - lists_query: precision 0.902, recall 0.902, support 102
    - lists_remove: precision 0.969, recall 0.904, support 104
    - music_dislikeness: precision 0.875, recall 0.875, support 8
    - music_likeness: precision 0.952, recall 0.833, support 72
    - music_query: precision 0.840, recall 0.900, support 70
    - music_settings: precision 0.429, recall 0.500, support 12
    - news_query: precision 0.873, recall 0.887, support 248
    - play_audiobook: precision 0.971, recall 0.805, support 82
    - play_game: precision 0.957, recall 0.943, support 70
    - play_music: precision 0.914, recall 0.903, support 352
    - play_podcasts: precision 0.952, recall 0.936, support 126
    - play_radio: precision 0.908, recall 0.889, support 144
    - qa_currency: precision 0.962, recall 0.974, support 78
    - qa_definition: precision 0.707, recall 0.930, support 114
    - qa_factoid: precision 0.673, recall 0.855, support 282
    - qa_maths: precision 0.862, recall 1.000, support 50
    - qa_stock: precision 0.794, recall 0.962, support 52
    - recommendation_events: precision 0.810, recall 0.744, support 86
    - recommendation_locations: precision 0.732, recall 0.968, support 62
    - recommendation_movies: precision 0.756, recall 0.850, support 40
    - social_post: precision 0.987, recall 0.932, support 162
    - social_query: precision 0.804, recall 0.900, support 50
    - takeaway_order: precision 0.881, recall 0.841, support 44
    - takeaway_query: precision 0.923, recall 0.857, support 70
    - transport_query: precision 0.897, recall 0.765, support 102
    - transport_taxi: precision 0.920, recall 1.000, support 46
    - transport_ticket: precision 0.945, recall 0.986, support 70
    - transport_traffic: precision 0.811, recall 1.000, support 30
    - weather_query: precision 0.971, recall 0.958, support 312
    - (invalid): precision 0.000, recall 0.000, support 0
    - en confusion: alarm_query->alarm_set 1, alarm_remove->alarm_set 1, audio_volume_mute->calendar_remove 1, audio_volume_other->audio_volume_up 2, audio_volume_up->qa_factoid 1, audio_volume_up->social_query 1, calendar_query->calendar_set 3, calendar_query->datetime_query 5
    - hi confusion: alarm_query->alarm_remove 1, alarm_query->alarm_set 2, alarm_query->calendar_query 1, audio_volume_mute->audio_volume_down 2, audio_volume_mute->calendar_remove 1, audio_volume_mute->iot_wemo_off 1, audio_volume_up->iot_hue_lightoff 1, audio_volume_up->qa_factoid 1
- cpu-floor: quality 0.828 (95% interval 0.818 to 0.838), n=5948, must-pass 0.828, cost INR 0.0/1k, latency not recorded
  - en: 0.836 on 2974 examples (0.823 to 0.849)
  - hi: 0.819 on 2974 examples (0.804 to 0.833)
  - paired quality difference versus baseline: -0.051 (-0.061 to -0.042) on 5948 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: alarm_query (0.853 vs 0.926, n=68); alarm_remove (0.786 vs 0.976, n=42); alarm_set (0.842 vs 1.000, n=82); audio_volume_down (0.909 vs 1.000, n=22); audio_volume_mute (0.828 vs 0.922, n=64); audio_volume_other (0.500 vs 0.833, n=12); audio_volume_up (0.692 vs 0.846, n=26); calendar_query (0.790 vs 0.821, n=252)
  - labels where the candidate beats the baseline: calendar_set (0.914 vs 0.895, n=418); cooking_recipe (0.868 vs 0.806, n=144); general_quirky (0.648 vs 0.468, n=338); iot_hue_lightup (0.833 vs 0.815, n=54); play_music (0.926 vs 0.903, n=352)
  - classification accuracy 0.828 on 5948 labelled examples
    - alarm_query: precision 0.935, recall 0.853, support 68
    - alarm_remove: precision 0.971, recall 0.786, support 42
    - alarm_set: precision 0.821, recall 0.842, support 82
    - audio_volume_down: precision 0.909, recall 0.909, support 22
    - audio_volume_mute: precision 0.930, recall 0.828, support 64
    - audio_volume_other: precision 1.000, recall 0.500, support 12
    - audio_volume_up: precision 0.692, recall 0.692, support 26
    - calendar_query: precision 0.686, recall 0.790, support 252
    - calendar_remove: precision 0.894, recall 0.881, support 134
    - calendar_set: precision 0.853, recall 0.914, support 418
    - cooking_recipe: precision 0.880, recall 0.868, support 144
    - datetime_convert: precision 0.818, recall 0.600, support 30
    - datetime_query: precision 0.854, recall 0.898, support 176
    - email_addcontact: precision 0.600, recall 0.625, support 24
    - email_query: precision 0.948, recall 0.916, support 238
    - email_querycontact: precision 0.771, recall 0.712, support 52
    - email_sendemail: precision 0.945, recall 0.903, support 228
    - general_greet: precision 0.000, recall 0.000, support 2
    - general_joke: precision 1.000, recall 0.895, support 38
    - general_quirky: precision 0.520, recall 0.648, support 338
    - iot_cleaning: precision 1.000, recall 0.865, support 52
    - iot_coffee: precision 1.000, recall 0.903, support 72
    - iot_hue_lightchange: precision 0.861, recall 0.861, support 72
    - iot_hue_lightdim: precision 0.825, recall 0.786, support 42
    - iot_hue_lightoff: precision 0.904, recall 0.872, support 86
    - iot_hue_lighton: precision 0.333, recall 0.167, support 6
    - iot_hue_lightup: precision 0.900, recall 0.833, support 54
    - iot_wemo_off: precision 0.879, recall 0.806, support 36
    - iot_wemo_on: precision 0.929, recall 0.650, support 20
    - lists_createoradd: precision 0.823, recall 0.833, support 78
    - lists_query: precision 0.828, recall 0.804, support 102
    - lists_remove: precision 0.962, recall 0.731, support 104
    - music_dislikeness: precision 1.000, recall 0.125, support 8
    - music_likeness: precision 0.843, recall 0.597, support 72
    - music_query: precision 0.846, recall 0.786, support 70
    - music_settings: precision 0.667, recall 0.167, support 12
    - news_query: precision 0.845, recall 0.835, support 248
    - play_audiobook: precision 0.901, recall 0.780, support 82
    - play_game: precision 0.944, recall 0.729, support 70
    - play_music: precision 0.813, recall 0.926, support 352
    - play_podcasts: precision 0.974, recall 0.897, support 126
    - play_radio: precision 0.895, recall 0.889, support 144
    - qa_currency: precision 0.912, recall 0.936, support 78
    - qa_definition: precision 0.890, recall 0.781, support 114
    - qa_factoid: precision 0.621, recall 0.784, support 282
    - qa_maths: precision 0.830, recall 0.780, support 50
    - qa_stock: precision 0.860, recall 0.942, support 52
    - recommendation_events: precision 0.750, recall 0.663, support 86
    - recommendation_locations: precision 0.836, recall 0.823, support 62
    - recommendation_movies: precision 0.818, recall 0.675, support 40
    - social_post: precision 0.929, recall 0.889, support 162
    - social_query: precision 0.905, recall 0.760, support 50
    - takeaway_order: precision 0.723, recall 0.773, support 44
    - takeaway_query: precision 0.918, recall 0.643, support 70
    - transport_query: precision 0.772, recall 0.598, support 102
    - transport_taxi: precision 1.000, recall 0.957, support 46
    - transport_ticket: precision 0.936, recall 0.843, support 70
    - transport_traffic: precision 0.769, recall 1.000, support 30
    - weather_query: precision 0.913, recall 0.942, support 312
    - en confusion: alarm_query->alarm_set 4, alarm_query->calendar_set 1, alarm_remove->alarm_query 1, alarm_remove->alarm_set 1, alarm_remove->general_quirky 1, alarm_set->calendar_query 1, alarm_set->calendar_set 2, alarm_set->general_quirky 3
    - hi confusion: alarm_query->alarm_set 4, alarm_query->calendar_set 1, alarm_remove->alarm_query 2, alarm_remove->alarm_set 4, alarm_set->alarm_query 1, alarm_set->alarm_remove 1, alarm_set->calendar_set 4, alarm_set->general_quirky 1
- e5-small-lr: quality 0.848 (95% interval 0.837 to 0.857), n=5948, must-pass 0.848, cost INR 0.0/1k, latency p50 12.3 ms
  - en: 0.858 on 2974 examples (0.844 to 0.871)
  - hi: 0.838 on 2974 examples (0.822 to 0.852)
  - paired quality difference versus baseline: -0.031 (-0.041 to -0.022) on 5948 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: alarm_query (0.912 vs 0.926, n=68); alarm_remove (0.905 vs 0.976, n=42); alarm_set (0.939 vs 1.000, n=82); audio_volume_down (0.909 vs 1.000, n=22); audio_volume_mute (0.891 vs 0.922, n=64); audio_volume_up (0.769 vs 0.846, n=26); calendar_query (0.734 vs 0.821, n=252); calendar_remove (0.948 vs 0.993, n=134)
  - labels where the candidate beats the baseline: calendar_set (0.904 vs 0.895, n=418); cooking_recipe (0.910 vs 0.806, n=144); email_sendemail (0.939 vs 0.917, n=228); general_quirky (0.559 vs 0.468, n=338); iot_hue_lightup (0.852 vs 0.815, n=54); recommendation_events (0.756 vs 0.744, n=86)
  - classification accuracy 0.848 on 5948 labelled examples
    - alarm_query: precision 0.969, recall 0.912, support 68
    - alarm_remove: precision 0.905, recall 0.905, support 42
    - alarm_set: precision 0.828, recall 0.939, support 82
    - audio_volume_down: precision 0.870, recall 0.909, support 22
    - audio_volume_mute: precision 0.864, recall 0.891, support 64
    - audio_volume_other: precision 1.000, recall 0.833, support 12
    - audio_volume_up: precision 0.714, recall 0.769, support 26
    - calendar_query: precision 0.731, recall 0.734, support 252
    - calendar_remove: precision 0.901, recall 0.948, support 134
    - calendar_set: precision 0.857, recall 0.904, support 418
    - cooking_recipe: precision 0.910, recall 0.910, support 144
    - datetime_convert: precision 0.952, recall 0.667, support 30
    - datetime_query: precision 0.890, recall 0.920, support 176
    - email_addcontact: precision 0.636, recall 0.583, support 24
    - email_query: precision 0.956, recall 0.912, support 238
    - email_querycontact: precision 0.704, recall 0.731, support 52
    - email_sendemail: precision 0.926, recall 0.939, support 228
    - general_greet: precision 0.000, recall 0.000, support 2
    - general_joke: precision 0.897, recall 0.921, support 38
    - general_quirky: precision 0.576, recall 0.559, support 338
    - iot_cleaning: precision 1.000, recall 0.885, support 52
    - iot_coffee: precision 1.000, recall 0.972, support 72
    - iot_hue_lightchange: precision 0.878, recall 0.903, support 72
    - iot_hue_lightdim: precision 0.907, recall 0.929, support 42
    - iot_hue_lightoff: precision 0.928, recall 0.895, support 86
    - iot_hue_lighton: precision 0.429, recall 0.500, support 6
    - iot_hue_lightup: precision 0.920, recall 0.852, support 54
    - iot_wemo_off: precision 1.000, recall 0.806, support 36
    - iot_wemo_on: precision 0.938, recall 0.750, support 20
    - lists_createoradd: precision 0.873, recall 0.795, support 78
    - lists_query: precision 0.850, recall 0.833, support 102
    - lists_remove: precision 0.936, recall 0.846, support 104
    - music_dislikeness: precision 1.000, recall 0.625, support 8
    - music_likeness: precision 0.906, recall 0.806, support 72
    - music_query: precision 0.879, recall 0.829, support 70
    - music_settings: precision 0.667, recall 0.167, support 12
    - news_query: precision 0.820, recall 0.883, support 248
    - play_audiobook: precision 0.836, recall 0.744, support 82
    - play_game: precision 0.859, recall 0.871, support 70
    - play_music: precision 0.835, recall 0.903, support 352
    - play_podcasts: precision 0.933, recall 0.889, support 126
    - play_radio: precision 0.824, recall 0.875, support 144
    - qa_currency: precision 0.973, recall 0.910, support 78
    - qa_definition: precision 0.838, recall 0.816, support 114
    - qa_factoid: precision 0.743, recall 0.787, support 282
    - qa_maths: precision 0.767, recall 0.920, support 50
    - qa_stock: precision 0.783, recall 0.904, support 52
    - recommendation_events: precision 0.783, recall 0.756, support 86
    - recommendation_locations: precision 0.768, recall 0.855, support 62
    - recommendation_movies: precision 0.811, recall 0.750, support 40
    - social_post: precision 0.961, recall 0.901, support 162
    - social_query: precision 0.867, recall 0.780, support 50
    - takeaway_order: precision 0.837, recall 0.818, support 44
    - takeaway_query: precision 0.947, recall 0.771, support 70
    - transport_query: precision 0.800, recall 0.706, support 102
    - transport_taxi: precision 0.957, recall 0.957, support 46
    - transport_ticket: precision 0.881, recall 0.843, support 70
    - transport_traffic: precision 0.682, recall 1.000, support 30
    - weather_query: precision 0.946, recall 0.949, support 312
    - en confusion: alarm_query->alarm_set 2, alarm_query->calendar_set 1, alarm_remove->alarm_set 1, alarm_set->calendar_set 1, alarm_set->datetime_query 1, audio_volume_down->audio_volume_up 1, audio_volume_mute->alarm_remove 1, audio_volume_mute->calendar_remove 1
    - hi confusion: alarm_query->alarm_set 1, alarm_query->calendar_query 1, alarm_query->calendar_set 1, alarm_remove->alarm_set 2, alarm_remove->audio_volume_mute 1, alarm_set->alarm_query 1, alarm_set->calendar_set 1, alarm_set->datetime_query 1

## Provenance

Rows: real. Labels: human. Licence: CC-BY-4.0.

## Cascade proposals

- cpu-floor: fall back when the candidate predicts alarm_query, alarm_set, audio_volume_down, audio_volume_mute, audio_volume_up, calendar_query, calendar_remove, calendar_set, and 31 more. Fallback rate 0.849, quality 0.8763, cost INR 15.6493/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- e5-small-lr: fall back when the candidate predicts alarm_query, alarm_remove, alarm_set, audio_volume_down, audio_volume_mute, audio_volume_up, calendar_query, calendar_remove, and 32 more. Fallback rate 0.8136, quality 0.8729, cost INR 14.9954/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.

## Why

- cpu-floor did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance
- e5-small-lr did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance

## Warnings

- Split was taken from the published split field, not from pord's seeded split.

## Rollout plan

A person approves each stage. The local proxy can then:
1. Keep the current model as the fallback.
2. Shadow the new bundle on a copy of live requests.
3. Send about 5 percent of traffic, then 25, then 50, then 100, recording who approved each step.
4. Fall back on timeout, error, or an invalid label.
5. Roll back by sending the task to the previous route.

Language labels use the method recorded on each trace and should be checked on a sample.

## Disagreements

- en-US-8 (en): baseline='play_music' candidate='weather_query' label='iot_hue_lightchange'
- en-US-14 (en): baseline='iot_hue_lighton' candidate='qa_factoid' label='iot_hue_lighton'
- en-US-31 (en): baseline='iot_cleaning' candidate='email_querycontact' label='iot_cleaning'
- en-US-41 (en): baseline='iot_hue_lightdim' candidate='general_quirky' label='general_quirky'
- en-US-46 (en): baseline='general_greet' candidate='general_quirky' label='general_greet'
- en-US-122 (en): baseline='general_joke' candidate='email_sendemail' label='general_joke'
- en-US-250 (en): baseline='play_music' candidate='general_quirky' label='play_music'
- en-US-258 (en): baseline='audio_volume_up' candidate='play_music' label='audio_volume_up'
- en-US-286 (en): baseline='iot_hue_lighton' candidate='iot_hue_lightup' label='iot_hue_lighton'
- en-US-297 (en): baseline='music_settings' candidate='play_music' label='play_music'
- en-US-310 (en): baseline='datetime_query' candidate='calendar_query' label='datetime_query'
- en-US-321 (en): baseline='alarm_remove' candidate='general_quirky' label='iot_wemo_off'
- en-US-329 (en): baseline='qa_factoid' candidate='general_quirky' label='play_music'
- en-US-385 (en): baseline='news_query' candidate='datetime_query' label='news_query'
- en-US-426 (en): baseline='iot_wemo_on' candidate='iot_wemo_off' label='iot_wemo_on'
- en-US-512 (en): baseline='general_quirky' candidate='play_music' label='weather_query'
- en-US-525 (en): baseline='takeaway_query' candidate='takeaway_order' label='takeaway_query'
- en-US-680 (en): baseline='qa_stock' candidate='qa_factoid' label='news_query'
- en-US-761 (en): baseline='music_query' candidate='music_likeness' label='music_query'
- en-US-779 (en): baseline='play_music' candidate='weather_query' label='play_music'
