This is a practice set, not a decision about a startup's traffic.

# Pord report: support-intent

Do not switch. No cheaper candidate passed the held-out comparison.

Eval suite: hinglish-support-intent-v1. Held-out examples: 300.
Price table date: 2026-12-20. USD/INR: 92.23.

## Candidates

- baseline: quality 0.940 (95% interval 0.915 to 0.960), n=300, must-pass 0.920, cost INR 3.4215/1k, latency p50 747.49 ms
  - en: 0.963 on 142 examples (0.931 to 0.989)
  - hi: 0.887 on 60 examples (0.812 to 0.950)
  - hinglish: 0.939 on 98 examples (0.893 to 0.977)
  - classification accuracy 0.920 on 300 labelled examples
    - billing_dispute: precision 0.929, recall 0.650, support 20
    - cancel_order: precision 1.000, recall 1.000, support 40
    - feedback_or_other: precision 1.000, recall 1.000, support 20
    - kyc_verification: precision 0.881, recall 0.925, support 40
    - login_issue: precision 1.000, recall 0.725, support 40
    - network_or_recharge_issue: precision 1.000, recall 0.975, support 40
    - order_delay: precision 1.000, recall 0.950, support 20
    - payment_failed: precision 0.556, recall 1.000, support 20
    - refund_status: precision 0.950, recall 0.950, support 20
    - wrong_or_damaged_item: precision 0.976, recall 1.000, support 40
    - en confusion: billing_dispute->payment_failed 3, login_issue->kyc_verification 2, login_issue->payment_failed 1, refund_status->billing_dispute 1
    - hi confusion: billing_dispute->payment_failed 2, billing_dispute->refund_status 1, kyc_verification->payment_failed 2, login_issue->kyc_verification 1, login_issue->payment_failed 3
    - hinglish confusion: billing_dispute->payment_failed 1, kyc_verification->payment_failed 1, login_issue->kyc_verification 2, login_issue->payment_failed 2, network_or_recharge_issue->payment_failed 1, order_delay->wrong_or_damaged_item 1
- bharat-tiny-v2: quality 0.022 (95% interval 0.009 to 0.037), n=300, must-pass 0.013, cost INR 35.5556/1k, latency p50 2420.73 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - sequential latency on Linux-6.12.120+-x86_64-with-glibc2.39 implies INR 107.588/1k at the stated utilisation. The decision cost above still uses the default GPU table.
  - break-even hourly price at this measured latency: 0.2: INR 1.02/hour, 0.5: INR 2.54/hour, 0.8: INR 4.07/hour
  - en: 0.044 on 142 examples (0.016 to 0.076)
  - hi: 0.000 on 60 examples (0.000 to 0.000)
  - hinglish: 0.003 on 98 examples (0.000 to 0.008)
  - paired quality difference versus baseline: -0.918 (-0.942 to -0.892) on 300 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: billing_dispute (0.000 vs 0.650, n=20); cancel_order (0.000 vs 1.000, n=40); feedback_or_other (0.000 vs 1.000, n=20); kyc_verification (0.000 vs 0.925, n=40); login_issue (0.000 vs 0.725, n=40); network_or_recharge_issue (0.000 vs 0.975, n=40); order_delay (0.000 vs 0.950, n=20); payment_failed (0.200 vs 1.000, n=20)
  - classification accuracy 0.013 on 300 labelled examples
    - billing_dispute: precision 0.000, recall 0.000, support 20
    - cancel_order: precision 0.000, recall 0.000, support 40
    - feedback_or_other: precision 0.000, recall 0.000, support 20
    - kyc_verification: precision 0.000, recall 0.000, support 40
    - login_issue: precision 0.000, recall 0.000, support 40
    - network_or_recharge_issue: precision 0.000, recall 0.000, support 40
    - order_delay: precision 0.000, recall 0.000, support 20
    - payment_failed: precision 0.286, recall 0.200, support 20
    - refund_status: precision 0.000, recall 0.000, support 20
    - wrong_or_damaged_item: precision 0.000, recall 0.000, support 40
    - (invalid): precision 0.000, recall 0.000, support 0
    - en confusion: billing_dispute->payment_failed 1, billing_dispute->(invalid) 9, cancel_order->payment_failed 3, cancel_order->(invalid) 17, feedback_or_other->(invalid) 14, kyc_verification->(invalid) 17, login_issue->payment_failed 3, login_issue->(invalid) 12
    - hi confusion: billing_dispute->(invalid) 5, cancel_order->(invalid) 8, feedback_or_other->(invalid) 5, kyc_verification->(invalid) 6, login_issue->(invalid) 8, network_or_recharge_issue->(invalid) 10, order_delay->(invalid) 3, payment_failed->(invalid) 1
    - hinglish confusion: billing_dispute->(invalid) 5, cancel_order->(invalid) 12, feedback_or_other->(invalid) 1, kyc_verification->(invalid) 17, login_issue->(invalid) 17, network_or_recharge_issue->(invalid) 11, order_delay->(invalid) 7, payment_failed->(invalid) 12
- keyword-rules: quality 0.613 (95% interval 0.568 to 0.652), n=300, must-pass 0.483, cost INR 0.0/1k, latency p50 0.01 ms
  - en: 0.678 on 142 examples (0.620 to 0.741)
  - hi: 0.362 on 60 examples (0.300 to 0.438)
  - hinglish: 0.671 on 98 examples (0.587 to 0.740)
  - paired quality difference versus baseline: -0.328 (-0.372 to -0.287) on 300 examples
  - licence: unknown. Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.
  - labels where the candidate loses to the baseline: billing_dispute (0.000 vs 0.650, n=20); cancel_order (0.525 vs 1.000, n=40); feedback_or_other (0.850 vs 1.000, n=20); kyc_verification (0.600 vs 0.925, n=40); login_issue (0.475 vs 0.725, n=40); network_or_recharge_issue (0.375 vs 0.975, n=40); order_delay (0.600 vs 0.950, n=20); payment_failed (0.550 vs 1.000, n=20)
  - classification accuracy 0.483 on 300 labelled examples
    - billing_dispute: precision 0.000, recall 0.000, support 20
    - cancel_order: precision 0.955, recall 0.525, support 40
    - feedback_or_other: precision 0.129, recall 0.850, support 20
    - kyc_verification: precision 0.774, recall 0.600, support 40
    - login_issue: precision 1.000, recall 0.475, support 40
    - network_or_recharge_issue: precision 1.000, recall 0.375, support 40
    - order_delay: precision 0.600, recall 0.600, support 20
    - payment_failed: precision 0.355, recall 0.550, support 20
    - refund_status: precision 0.789, recall 0.750, support 20
    - wrong_or_damaged_item: precision 1.000, recall 0.275, support 40
    - en confusion: billing_dispute->cancel_order 1, billing_dispute->feedback_or_other 6, billing_dispute->order_delay 1, billing_dispute->refund_status 2, cancel_order->feedback_or_other 8, cancel_order->order_delay 2, feedback_or_other->order_delay 1, kyc_verification->feedback_or_other 3
    - hi confusion: billing_dispute->payment_failed 5, cancel_order->feedback_or_other 4, feedback_or_other->order_delay 2, kyc_verification->payment_failed 6, login_issue->feedback_or_other 4, login_issue->payment_failed 4, network_or_recharge_issue->feedback_or_other 7, network_or_recharge_issue->payment_failed 3
    - hinglish confusion: billing_dispute->feedback_or_other 3, billing_dispute->refund_status 2, cancel_order->feedback_or_other 5, kyc_verification->feedback_or_other 5, kyc_verification->payment_failed 2, login_issue->feedback_or_other 2, login_issue->kyc_verification 3, network_or_recharge_issue->feedback_or_other 6
- qwen-0.5b: quality 0.527 (95% interval 0.483 to 0.565), n=300, must-pass 0.373, cost INR 35.5556/1k, latency p50 399.23 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - sequential latency on Linux-6.12.120+-x86_64-with-glibc2.39 implies INR 17.7436/1k at the stated utilisation. The decision cost above still uses the default GPU table.
  - break-even hourly price at this measured latency: 0.2: INR 6.17/hour, 0.5: INR 15.43/hour, 0.8: INR 24.68/hour
  - en: 0.574 on 142 examples (0.516 to 0.639)
  - hi: 0.388 on 60 examples (0.312 to 0.463)
  - hinglish: 0.546 on 98 examples (0.467 to 0.617)
  - paired quality difference versus baseline: -0.412 (-0.457 to -0.372) on 300 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: billing_dispute (0.050 vs 0.650, n=20); cancel_order (0.475 vs 1.000, n=40); feedback_or_other (0.200 vs 1.000, n=20); kyc_verification (0.350 vs 0.925, n=40); login_issue (0.300 vs 0.725, n=40); network_or_recharge_issue (0.100 vs 0.975, n=40); order_delay (0.050 vs 0.950, n=20); payment_failed (0.450 vs 1.000, n=20)
  - classification accuracy 0.373 on 300 labelled examples
    - billing_dispute: precision 0.500, recall 0.050, support 20
    - cancel_order: precision 0.905, recall 0.475, support 40
    - feedback_or_other: precision 0.800, recall 0.200, support 20
    - kyc_verification: precision 1.000, recall 0.350, support 40
    - login_issue: precision 1.000, recall 0.300, support 40
    - network_or_recharge_issue: precision 1.000, recall 0.100, support 40
    - order_delay: precision 0.125, recall 0.050, support 20
    - payment_failed: precision 0.818, recall 0.450, support 20
    - refund_status: precision 0.283, recall 0.750, support 20
    - wrong_or_damaged_item: precision 0.198, recall 0.825, support 40
    - (invalid): precision 0.000, recall 0.000, support 0
    - en confusion: billing_dispute->cancel_order 1, billing_dispute->refund_status 3, billing_dispute->wrong_or_damaged_item 4, billing_dispute->(invalid) 1, cancel_order->refund_status 1, cancel_order->wrong_or_damaged_item 7, feedback_or_other->billing_dispute 1, feedback_or_other->order_delay 5
    - hi confusion: billing_dispute->refund_status 2, billing_dispute->wrong_or_damaged_item 3, cancel_order->refund_status 2, cancel_order->wrong_or_damaged_item 6, feedback_or_other->refund_status 2, feedback_or_other->wrong_or_damaged_item 1, kyc_verification->feedback_or_other 1, kyc_verification->refund_status 3
    - hinglish confusion: billing_dispute->refund_status 2, billing_dispute->wrong_or_damaged_item 3, cancel_order->refund_status 1, cancel_order->wrong_or_damaged_item 4, feedback_or_other->order_delay 1, kyc_verification->payment_failed 1, kyc_verification->wrong_or_damaged_item 8, login_issue->wrong_or_damaged_item 12
- qwen-1.5b: quality 0.768 (95% interval 0.729 to 0.813), n=300, must-pass 0.693, cost INR 35.5556/1k, latency p50 975.56 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - sequential latency on Linux-6.12.120+-x86_64-with-glibc2.39 implies INR 43.3582/1k at the stated utilisation. The decision cost above still uses the default GPU table.
  - break-even hourly price at this measured latency: 0.2: INR 2.53/hour, 0.5: INR 6.31/hour, 0.8: INR 10.1/hour
  - en: 0.785 on 142 examples (0.724 to 0.831)
  - hi: 0.600 on 60 examples (0.487 to 0.700)
  - hinglish: 0.847 on 98 examples (0.778 to 0.901)
  - paired quality difference versus baseline: -0.172 (-0.213 to -0.126) on 300 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: billing_dispute (0.050 vs 0.650, n=20); cancel_order (0.700 vs 1.000, n=40); feedback_or_other (0.300 vs 1.000, n=20); kyc_verification (0.600 vs 0.925, n=40); network_or_recharge_issue (0.625 vs 0.975, n=40); order_delay (0.800 vs 0.950, n=20); payment_failed (0.850 vs 1.000, n=20); refund_status (0.800 vs 0.950, n=20)
  - labels where the candidate beats the baseline: login_issue (0.875 vs 0.725, n=40)
  - classification accuracy 0.693 on 300 labelled examples
    - billing_dispute: precision 0.143, recall 0.050, support 20
    - cancel_order: precision 1.000, recall 0.700, support 40
    - feedback_or_other: precision 0.857, recall 0.300, support 20
    - kyc_verification: precision 0.960, recall 0.600, support 40
    - login_issue: precision 0.875, recall 0.875, support 40
    - network_or_recharge_issue: precision 0.926, recall 0.625, support 40
    - order_delay: precision 0.457, recall 0.800, support 20
    - payment_failed: precision 0.309, recall 0.850, support 20
    - refund_status: precision 0.667, recall 0.800, support 20
    - wrong_or_damaged_item: precision 0.800, recall 1.000, support 40
    - (invalid): precision 0.000, recall 0.000, support 0
    - en confusion: billing_dispute->payment_failed 7, billing_dispute->refund_status 2, cancel_order->order_delay 3, feedback_or_other->network_or_recharge_issue 1, feedback_or_other->order_delay 3, feedback_or_other->wrong_or_damaged_item 4, feedback_or_other->(invalid) 2, kyc_verification->login_issue 2
    - hi confusion: billing_dispute->login_issue 1, billing_dispute->payment_failed 4, cancel_order->order_delay 1, cancel_order->refund_status 4, cancel_order->wrong_or_damaged_item 1, feedback_or_other->billing_dispute 1, feedback_or_other->order_delay 1, feedback_or_other->payment_failed 1
    - hinglish confusion: billing_dispute->payment_failed 5, cancel_order->order_delay 2, cancel_order->wrong_or_damaged_item 1, feedback_or_other->order_delay 1, kyc_verification->feedback_or_other 1, kyc_verification->login_issue 1, kyc_verification->payment_failed 3, login_issue->kyc_verification 1
- qwen3-4b: quality 0.820 (95% interval 0.780 to 0.855), n=300, must-pass 0.760, cost INR 35.5556/1k, latency not recorded
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - en: 0.836 on 142 examples (0.778 to 0.884)
  - hi: 0.713 on 60 examples (0.613 to 0.800)
  - hinglish: 0.862 on 98 examples (0.801 to 0.916)
  - paired quality difference versus baseline: -0.120 (-0.158 to -0.087) on 300 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: billing_dispute (0.300 vs 0.650, n=20); cancel_order (0.650 vs 1.000, n=40); feedback_or_other (0.800 vs 1.000, n=20); kyc_verification (0.775 vs 0.925, n=40); login_issue (0.475 vs 0.725, n=40); network_or_recharge_issue (0.875 vs 0.975, n=40); order_delay (0.900 vs 0.950, n=20); payment_failed (0.900 vs 1.000, n=20)
  - classification accuracy 0.760 on 300 labelled examples
    - billing_dispute: precision 0.750, recall 0.300, support 20
    - cancel_order: precision 0.963, recall 0.650, support 40
    - feedback_or_other: precision 0.889, recall 0.800, support 20
    - kyc_verification: precision 0.756, recall 0.775, support 40
    - login_issue: precision 1.000, recall 0.475, support 40
    - network_or_recharge_issue: precision 0.761, recall 0.875, support 40
    - order_delay: precision 0.562, recall 0.900, support 20
    - payment_failed: precision 0.462, recall 0.900, support 20
    - refund_status: precision 0.950, recall 0.950, support 20
    - wrong_or_damaged_item: precision 0.800, recall 1.000, support 40
    - en confusion: billing_dispute->cancel_order 1, billing_dispute->payment_failed 5, billing_dispute->refund_status 1, cancel_order->order_delay 3, cancel_order->wrong_or_damaged_item 1, feedback_or_other->order_delay 1, feedback_or_other->wrong_or_damaged_item 2, kyc_verification->payment_failed 1
    - hi confusion: billing_dispute->payment_failed 5, cancel_order->order_delay 4, cancel_order->wrong_or_damaged_item 1, feedback_or_other->order_delay 1, kyc_verification->feedback_or_other 1, kyc_verification->payment_failed 4, login_issue->kyc_verification 3, login_issue->network_or_recharge_issue 2
    - hinglish confusion: billing_dispute->kyc_verification 1, billing_dispute->payment_failed 1, cancel_order->order_delay 2, cancel_order->wrong_or_damaged_item 3, kyc_verification->feedback_or_other 1, kyc_verification->payment_failed 2, login_issue->kyc_verification 3, login_issue->network_or_recharge_issue 1
- qwen3-8b-4bit: quality 0.843 (95% interval 0.802 to 0.875), n=300, must-pass 0.790, cost INR 35.5556/1k, latency not recorded
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - en: 0.836 on 142 examples (0.783 to 0.884)
  - hi: 0.812 on 60 examples (0.738 to 0.900)
  - hinglish: 0.870 on 98 examples (0.816 to 0.923)
  - paired quality difference versus baseline: -0.098 (-0.135 to -0.062) on 300 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: billing_dispute (0.400 vs 0.650, n=20); cancel_order (0.625 vs 1.000, n=40); feedback_or_other (0.950 vs 1.000, n=20); kyc_verification (0.900 vs 0.925, n=40); login_issue (0.450 vs 0.725, n=40); network_or_recharge_issue (0.875 vs 0.975, n=40); payment_failed (0.900 vs 1.000, n=20); wrong_or_damaged_item (0.975 vs 1.000, n=40)
  - labels where the candidate beats the baseline: order_delay (1.000 vs 0.950, n=20)
  - classification accuracy 0.790 on 300 labelled examples
    - billing_dispute: precision 0.800, recall 0.400, support 20
    - cancel_order: precision 1.000, recall 0.625, support 40
    - feedback_or_other: precision 0.613, recall 0.950, support 20
    - kyc_verification: precision 0.818, recall 0.900, support 40
    - login_issue: precision 1.000, recall 0.450, support 40
    - network_or_recharge_issue: precision 0.686, recall 0.875, support 40
    - order_delay: precision 0.741, recall 1.000, support 20
    - payment_failed: precision 0.581, recall 0.900, support 20
    - refund_status: precision 0.905, recall 0.950, support 20
    - wrong_or_damaged_item: precision 0.929, recall 0.975, support 40
    - en confusion: billing_dispute->feedback_or_other 1, billing_dispute->payment_failed 5, billing_dispute->refund_status 1, cancel_order->feedback_or_other 4, cancel_order->order_delay 3, feedback_or_other->wrong_or_damaged_item 1, kyc_verification->payment_failed 1, login_issue->kyc_verification 3
    - hi confusion: billing_dispute->payment_failed 3, billing_dispute->refund_status 1, cancel_order->feedback_or_other 2, kyc_verification->payment_failed 1, login_issue->kyc_verification 4, login_issue->network_or_recharge_issue 2, login_issue->payment_failed 1, network_or_recharge_issue->feedback_or_other 1
    - hinglish confusion: billing_dispute->network_or_recharge_issue 1, cancel_order->feedback_or_other 3, cancel_order->order_delay 1, cancel_order->payment_failed 1, cancel_order->wrong_or_damaged_item 1, kyc_verification->network_or_recharge_issue 1, kyc_verification->payment_failed 1, login_issue->kyc_verification 1
- qwen3-8b-lora: quality 0.963 (95% interval 0.945 to 0.980), n=300, must-pass 0.950, cost INR 35.5556/1k, latency not recorded
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - en: 0.963 on 142 examples (0.937 to 0.989)
  - hi: 0.950 on 60 examples (0.887 to 0.988)
  - hinglish: 0.969 on 98 examples (0.931 to 0.992)
  - paired quality difference versus baseline: 0.022 (0.003 to 0.045) on 300 examples
  - licence: allowed. Licence allows the stated use.
  - labels where the candidate loses to the baseline: network_or_recharge_issue (0.825 vs 0.975, n=40)
  - labels where the candidate beats the baseline: billing_dispute (0.850 vs 0.650, n=20); kyc_verification (1.000 vs 0.925, n=40); login_issue (0.900 vs 0.725, n=40); order_delay (1.000 vs 0.950, n=20)
  - classification accuracy 0.950 on 300 labelled examples
    - billing_dispute: precision 0.895, recall 0.850, support 20
    - cancel_order: precision 0.976, recall 1.000, support 40
    - feedback_or_other: precision 0.952, recall 1.000, support 20
    - kyc_verification: precision 0.930, recall 1.000, support 40
    - login_issue: precision 0.973, recall 0.900, support 40
    - network_or_recharge_issue: precision 0.971, recall 0.825, support 40
    - order_delay: precision 1.000, recall 1.000, support 20
    - payment_failed: precision 0.769, recall 1.000, support 20
    - refund_status: precision 1.000, recall 0.950, support 20
    - wrong_or_damaged_item: precision 1.000, recall 1.000, support 40
    - en confusion: billing_dispute->payment_failed 1, login_issue->kyc_verification 1, login_issue->network_or_recharge_issue 1, network_or_recharge_issue->payment_failed 3, refund_status->billing_dispute 1
    - hi confusion: billing_dispute->cancel_order 1, login_issue->kyc_verification 1, network_or_recharge_issue->feedback_or_other 1, network_or_recharge_issue->payment_failed 1
    - hinglish confusion: billing_dispute->login_issue 1, login_issue->kyc_verification 1, network_or_recharge_issue->billing_dispute 1, network_or_recharge_issue->payment_failed 1
- sarvam-1: quality 0.441 (95% interval 0.397 to 0.482), n=300, must-pass 0.317, cost INR 35.5556/1k, latency p50 2771.16 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - sequential latency on Linux-6.12.120+-x86_64-with-glibc2.39 implies INR 123.1627/1k at the stated utilisation. The decision cost above still uses the default GPU table.
  - break-even hourly price at this measured latency: 0.2: INR 0.89/hour, 0.5: INR 2.22/hour, 0.8: INR 3.56/hour
  - en: 0.440 on 142 examples (0.366 to 0.500)
  - hi: 0.429 on 60 examples (0.342 to 0.533)
  - hinglish: 0.449 on 98 examples (0.372 to 0.536)
  - paired quality difference versus baseline: -0.499 (-0.551 to -0.453) on 300 examples
  - licence: restricted. Licence restricts commercial use, so this candidate cannot be recommended for a commercial switch.
  - labels where the candidate loses to the baseline: billing_dispute (0.000 vs 0.650, n=20); cancel_order (0.950 vs 1.000, n=40); feedback_or_other (0.000 vs 1.000, n=20); kyc_verification (0.075 vs 0.925, n=40); login_issue (0.175 vs 0.725, n=40); network_or_recharge_issue (0.100 vs 0.975, n=40); order_delay (0.000 vs 0.950, n=20); refund_status (0.650 vs 0.950, n=20)
  - classification accuracy 0.317 on 300 labelled examples
    - billing_dispute: precision 0.000, recall 0.000, support 20
    - cancel_order: precision 0.372, recall 0.950, support 40
    - feedback_or_other: precision 0.000, recall 0.000, support 20
    - kyc_verification: precision 1.000, recall 0.075, support 40
    - login_issue: precision 1.000, recall 0.175, support 40
    - network_or_recharge_issue: precision 1.000, recall 0.100, support 40
    - order_delay: precision 0.000, recall 0.000, support 20
    - payment_failed: precision 0.210, recall 1.000, support 20
    - refund_status: precision 0.684, recall 0.650, support 20
    - wrong_or_damaged_item: precision 0.769, recall 0.250, support 40
    - (invalid): precision 0.000, recall 0.000, support 0
    - en confusion: billing_dispute->cancel_order 1, billing_dispute->payment_failed 5, billing_dispute->refund_status 1, billing_dispute->(invalid) 3, feedback_or_other->cancel_order 3, feedback_or_other->payment_failed 1, feedback_or_other->(invalid) 10, kyc_verification->cancel_order 1
    - hi confusion: billing_dispute->payment_failed 5, cancel_order->(invalid) 1, feedback_or_other->payment_failed 1, feedback_or_other->refund_status 1, feedback_or_other->(invalid) 3, kyc_verification->payment_failed 6, login_issue->cancel_order 3, login_issue->payment_failed 5
    - hinglish confusion: billing_dispute->payment_failed 2, billing_dispute->(invalid) 3, cancel_order->payment_failed 1, feedback_or_other->(invalid) 1, kyc_verification->cancel_order 2, kyc_verification->payment_failed 8, kyc_verification->wrong_or_damaged_item 2, kyc_verification->(invalid) 5
- smollm-local: quality 0.017 (95% interval 0.006 to 0.031), n=300, must-pass 0.010, cost INR 35.5556/1k, latency p50 325.71 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - sequential latency on Linux-6.12.120+-x86_64-with-glibc2.39 implies INR 14.476/1k at the stated utilisation. The decision cost above still uses the default GPU table.
  - break-even hourly price at this measured latency: 0.2: INR 7.56/hour, 0.5: INR 18.91/hour, 0.8: INR 30.25/hour
  - en: 0.019 on 142 examples (0.004 to 0.044)
  - hi: 0.008 on 60 examples (0.000 to 0.021)
  - hinglish: 0.018 on 98 examples (0.003 to 0.043)
  - paired quality difference versus baseline: -0.923 (-0.948 to -0.895) on 300 examples
  - licence: unknown. Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.
  - labels where the candidate loses to the baseline: billing_dispute (0.000 vs 0.650, n=20); cancel_order (0.025 vs 1.000, n=40); feedback_or_other (0.000 vs 1.000, n=20); kyc_verification (0.000 vs 0.925, n=40); login_issue (0.025 vs 0.725, n=40); network_or_recharge_issue (0.000 vs 0.975, n=40); order_delay (0.000 vs 0.950, n=20); payment_failed (0.050 vs 1.000, n=20)
  - classification accuracy 0.010 on 300 labelled examples
    - billing_dispute: precision 0.000, recall 0.000, support 20
    - cancel_order: precision 1.000, recall 0.025, support 40
    - feedback_or_other: precision 0.000, recall 0.000, support 20
    - kyc_verification: precision 0.000, recall 0.000, support 40
    - login_issue: precision 1.000, recall 0.025, support 40
    - network_or_recharge_issue: precision 0.000, recall 0.000, support 40
    - order_delay: precision 0.000, recall 0.000, support 20
    - payment_failed: precision 0.111, recall 0.050, support 20
    - refund_status: precision 0.000, recall 0.000, support 20
    - wrong_or_damaged_item: precision 0.000, recall 0.000, support 40
    - (invalid): precision 0.000, recall 0.000, support 0
    - en confusion: billing_dispute->(invalid) 10, cancel_order->(invalid) 19, feedback_or_other->(invalid) 14, kyc_verification->payment_failed 1, kyc_verification->(invalid) 16, login_issue->(invalid) 14, network_or_recharge_issue->payment_failed 1, network_or_recharge_issue->(invalid) 18
    - hi confusion: billing_dispute->(invalid) 5, cancel_order->(invalid) 8, feedback_or_other->(invalid) 5, kyc_verification->(invalid) 6, login_issue->(invalid) 8, network_or_recharge_issue->(invalid) 10, order_delay->(invalid) 3, payment_failed->(invalid) 1
    - hinglish confusion: billing_dispute->(invalid) 5, cancel_order->(invalid) 12, feedback_or_other->(invalid) 1, kyc_verification->payment_failed 2, kyc_verification->(invalid) 15, login_issue->payment_failed 1, login_issue->(invalid) 16, network_or_recharge_issue->(invalid) 11
- smollm-lora: quality 0.032 (95% interval 0.020 to 0.048), n=300, must-pass 0.013, cost INR 35.5556/1k, latency p50 384.0 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - sequential latency on Linux-6.12.120+-x86_64-with-glibc2.39 implies INR 17.0667/1k at the stated utilisation. The decision cost above still uses the default GPU table.
  - break-even hourly price at this measured latency: 0.2: INR 6.42/hour, 0.5: INR 16.04/hour, 0.8: INR 25.66/hour
  - en: 0.012 on 142 examples (0.002 to 0.030)
  - hi: 0.058 on 60 examples (0.033 to 0.083)
  - hinglish: 0.043 on 98 examples (0.013 to 0.077)
  - paired quality difference versus baseline: -0.908 (-0.934 to -0.880) on 300 examples
  - licence: unknown. Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.
  - labels where the candidate loses to the baseline: billing_dispute (0.000 vs 0.650, n=20); cancel_order (0.025 vs 1.000, n=40); feedback_or_other (0.000 vs 1.000, n=20); kyc_verification (0.000 vs 0.925, n=40); login_issue (0.000 vs 0.725, n=40); network_or_recharge_issue (0.000 vs 0.975, n=40); order_delay (0.000 vs 0.950, n=20); payment_failed (0.150 vs 1.000, n=20)
  - classification accuracy 0.013 on 300 labelled examples
    - billing_dispute: precision 0.000, recall 0.000, support 20
    - cancel_order: precision 1.000, recall 0.025, support 40
    - feedback_or_other: precision 0.000, recall 0.000, support 20
    - kyc_verification: precision 0.000, recall 0.000, support 40
    - login_issue: precision 0.000, recall 0.000, support 40
    - network_or_recharge_issue: precision 0.000, recall 0.000, support 40
    - order_delay: precision 0.000, recall 0.000, support 20
    - payment_failed: precision 0.125, recall 0.150, support 20
    - refund_status: precision 0.000, recall 0.000, support 20
    - wrong_or_damaged_item: precision 0.000, recall 0.000, support 40
    - (invalid): precision 0.000, recall 0.000, support 0
    - en confusion: billing_dispute->payment_failed 1, billing_dispute->(invalid) 9, cancel_order->(invalid) 19, feedback_or_other->payment_failed 1, feedback_or_other->(invalid) 13, kyc_verification->(invalid) 17, login_issue->(invalid) 15, network_or_recharge_issue->payment_failed 1
    - hi confusion: billing_dispute->payment_failed 2, billing_dispute->(invalid) 3, cancel_order->payment_failed 2, cancel_order->(invalid) 6, feedback_or_other->payment_failed 2, feedback_or_other->(invalid) 3, kyc_verification->payment_failed 1, kyc_verification->(invalid) 5
    - hinglish confusion: billing_dispute->(invalid) 5, cancel_order->(invalid) 12, feedback_or_other->(invalid) 1, kyc_verification->payment_failed 3, kyc_verification->(invalid) 14, login_issue->kyc_verification 1, login_issue->payment_failed 1, login_issue->(invalid) 15

## Provenance

Rows: synthetic. Labels: model. Licence: CC-BY-4.0.
- Rows are recorded as synthetic. This comparison is not a startup export.
- Labels are recorded as model. A switch waits until a human sample of at least 20 labels agrees at least 90%.

## Cascade proposals

- bharat-tiny-v2: fall back when the candidate predicts (invalid), payment_failed. Fallback rate 1.0, quality 0.94, cost INR 3.4215/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- keyword-rules: fall back when the candidate predicts cancel_order, feedback_or_other, kyc_verification, order_delay, payment_failed, refund_status. Fallback rate 0.85, quality 0.9475, cost INR 2.9083/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- qwen-0.5b: fall back when the candidate predicts (invalid), billing_dispute, cancel_order, feedback_or_other, order_delay, refund_status, wrong_or_damaged_item. Fallback rate 0.8633, quality 0.94, cost INR 7.8132/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- qwen-1.5b: fall back when the candidate predicts (invalid), billing_dispute, feedback_or_other, login_issue, network_or_recharge_issue, order_delay, payment_failed, refund_status, and 1 more. Fallback rate 0.8233, quality 0.94, cost INR 9.0985/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- qwen3-4b: fall back when the candidate predicts billing_dispute, cancel_order, feedback_or_other, kyc_verification, network_or_recharge_issue, order_delay, payment_failed, wrong_or_damaged_item. Fallback rate 0.87, quality 0.945, cost INR 7.5989/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- qwen3-8b-4bit: fall back when the candidate predicts billing_dispute, feedback_or_other, kyc_verification, network_or_recharge_issue, order_delay, refund_status, wrong_or_damaged_item. Fallback rate 0.7533, quality 0.9325, cost INR 11.3479/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- qwen3-8b-lora: fall back when the candidate predicts billing_dispute, cancel_order, feedback_or_other, login_issue, network_or_recharge_issue. Fallback rate 0.5067, quality 0.9375, cost INR 19.2743/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- sarvam-1: fall back when the candidate predicts (invalid), cancel_order, feedback_or_other, payment_failed, refund_status, wrong_or_damaged_item. Fallback rate 0.9533, quality 0.9425, cost INR 4.9211/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- smollm-local: fall back when the candidate predicts (invalid), payment_failed. Fallback rate 0.9933, quality 0.9425, cost INR 3.6357/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.
- smollm-lora: fall back when the candidate predicts (invalid), kyc_verification, payment_failed. Fallback rate 0.9967, quality 0.94, cost INR 3.5286/1k. Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.

## Why

- bharat-tiny-v2 did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- keyword-rules did not pass: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance
- qwen-0.5b did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen-1.5b did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-4b did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-8b-4bit did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-8b-lora did not pass: cost per 1,000 requests is not lower than the baseline
- sarvam-1 did not pass: Licence restricts commercial use, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm-local did not pass: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm-lora did not pass: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline

## Warnings

- Split was taken from the published split field, not from pord's seeded split.
- This run uses the public synthetic dataset Sachin-099/hinglish-support-intents-india, CC BY 4.0. It is not a startup export.
- The free Gemini Helium quota on this key was 20 requests per day, so the held-out baseline used gemini-3.5-flash-lite.
- Language labels are heuristic-v0. Self-hosted costs use the default GPU price table, not a measured bill.
- Qwen2.5-0.5B-Instruct and Bharat-Tiny-LLM-v2 were scored on CPU. Bharat-Tiny-LLM-v2 often replied with free text instead of one allowed label.
- Qwen2.5-1.5B-Instruct was also scored on CPU.
- sarvamai/sarvam-1 was scored on CPU. Check its licence before any deployment.
- Rows are recorded as synthetic. This comparison is not a startup export.
- Labels are recorded as model. A switch waits until a human sample of at least 20 labels agrees at least 90%.

## Rollout plan

A person approves each stage. The local proxy can then:
1. Keep the current model as the fallback.
2. Shadow the new bundle on a copy of live requests.
3. Send about 5 percent of traffic, then 25, then 50, then 100, recording who approved each step.
4. Fall back on timeout, error, or an invalid label.
5. Roll back by sending the task to the previous route.

Language labels in this report come from heuristic-v0 and should be checked on a sample.
