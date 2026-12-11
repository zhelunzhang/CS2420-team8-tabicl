36 runs: 24 narrow, 12 wide

| rule | param | gates passed (narrow) | gates passed (wide) | worst agreement | worst KL | mean n narrow | mean n wide | wide row-stage speedup (mean, timed runs) | failures |
|---|---|---|---|---|---|---|---|---|---|
| fixed | 6 | 24/24 | 12/12 | 0.990 | 0.0004 | 6.0 | 6.0 | +29% |  |
| fixed | 8 | 24/24 | 7/12 | 0.968 | 0.0026 | 8.0 | 8.0 | +42% | bioresponse_s0(n=8,0.973) christine_s0(n=8,0.968) christine_s1(n=8,0.970) christine_s2(n=8,0.979) synth512_s2(n=8,0.980) |
| fixed | 10 | 24/24 | 4/12 | 0.968 | 0.0044 | 10.0 | 10.0 | +61% | bioresponse_s0(n=10,0.968) bioresponse_s1(n=10,0.971) bioresponse_s2(n=10,0.977) christine_s0(n=10,0.969) christine_s1(n=10,0.970) christine_s2(n=10,0.977) |
| fixed | 12 | 21/24 | 3/12 | 0.889 | 0.0457 | 12.0 | 12.0 | +85% | adult_s101(n=12,0.979) bioresponse_s0(n=12,0.964) bioresponse_s1(n=12,0.969) bioresponse_s2(n=12,0.974) christine_s0(n=12,0.969) christine_s1(n=12,0.969) |
| rho_thr | 0.999 | 24/24 | 12/12 | 0.991 | 0.0002 | 3.8 | 4.2 | +18% |  |
| rho_thr | 0.995 | 24/24 | 6/12 | 0.889 | 0.0457 | 6.6 | 10.2 | +65% | christine_s0(n=11,0.970) christine_s1(n=8,0.970) christine_s2(n=9,0.977) synth512_s0(n=12,0.893) synth512_s1(n=12,0.895) synth512_s2(n=12,0.889) |
| rho_thr | 0.99 | 23/24 | 4/12 | 0.878 | 0.0542 | 8.0 | 12.8 | +88% | bioresponse_s0(n=8,0.973) bioresponse_s1(n=9,0.976) christine_s0(n=13,0.966) christine_s1(n=13,0.965) christine_s2(n=13,0.975) jannis_q8192(n=13,0.979) |
| rho_thr | 0.98 | 23/24 | 3/12 | 0.878 | 0.0557 | 9.8 | 13.8 | +98% | bioresponse_s0(n=9,0.967) bioresponse_s1(n=12,0.969) bioresponse_s2(n=10,0.977) christine_s0(n=15,0.963) christine_s1(n=15,0.960) christine_s2(n=15,0.975) |
| rho_thr | 0.97 | 21/24 | 3/12 | 0.878 | 0.0557 | 12.0 | 15.2 | +124% | bioresponse_s0(n=14,0.967) bioresponse_s1(n=15,0.973) bioresponse_s2(n=15,0.974) christine_s0(n=15,0.963) christine_s1(n=15,0.960) christine_s2(n=15,0.975) |
| eps_rho | 0.005 | 24/24 | 12/12 | 0.990 | 0.0002 | 0.6 | 3.6 | +17% |  |
| eps_rho | 0.01 | 24/24 | 12/12 | 0.990 | 0.0002 | 2.7 | 6.2 | +30% |  |
| eps_rho | 0.02 | 24/24 | 12/12 | 0.990 | 0.0003 | 5.3 | 6.6 | +31% |  |
| eps_rho | 0.03 | 24/24 | 12/12 | 0.982 | 0.0009 | 6.1 | 6.8 | +33% |  |
| eps_rho | 0.05 | 24/24 | 8/12 | 0.973 | 0.0026 | 7.0 | 8.8 | +47% | bioresponse_s0(n=8,0.973) christine_s0(n=7,0.974) synth512_s1(n=10,0.977) synth512_s2(n=10,0.977) |
| eps_rho | 0.08 | 24/24 | 3/12 | 0.889 | 0.0457 | 9.2 | 12.9 | +105% | bioresponse_s0(n=16,0.963) bioresponse_s1(n=10,0.971) bioresponse_s2(n=15,0.974) christine_s0(n=12,0.969) christine_s1(n=12,0.969) christine_s2(n=12,0.979) |
| eps_rho | 0.12 | 23/24 | 3/12 | 0.878 | 0.0557 | 11.5 | 16.0 | +125% | bioresponse_s0(n=17,0.936) bioresponse_s1(n=17,0.962) bioresponse_s2(n=18,0.958) christine_s0(n=15,0.963) christine_s1(n=16,0.944) christine_s2(n=16,0.959) |
| kl_rho | 0.0005 | 24/24 | 11/12 | 0.973 | 0.0026 | 9.6 | 7.6 | +40% | bioresponse_s0(n=8,0.973) |
| kl_rho | 0.001 | 24/24 | 10/12 | 0.967 | 0.0046 | 11.5 | 9.3 | +69% | bioresponse_s0(n=14,0.967) bioresponse_s1(n=10,0.971) |
| kl_rho | 0.002 | 21/24 | 6/12 | 0.959 | 0.0064 | 14.0 | 12.8 | +85% | bioresponse_s0(n=16,0.963) bioresponse_s1(n=16,0.959) bioresponse_s2(n=14,0.975) christine_s0(n=7,0.974) christine_s1(n=15,0.960) christine_s2(n=12,0.979) |
| kl_rho | 0.003 | 20/24 | 6/12 | 0.960 | 0.0064 | 15.2 | 13.6 | +91% | adult_s101(n=18,0.975) bioresponse_s0(n=16,0.963) bioresponse_s1(n=17,0.962) bioresponse_s2(n=15,0.974) christine_s0(n=7,0.974) christine_s1(n=15,0.960) |
| kl_rho | 0.005 | 17/24 | 4/12 | 0.934 | 0.0202 | 17.1 | 15.2 | +132% | adult_s101(n=19,0.977) adult_s202(n=20,0.979) bioresponse_s0(n=20,0.934) bioresponse_s1(n=17,0.962) bioresponse_s2(n=18,0.958) christine_s0(n=12,0.969) |
| kl_rho | 0.01 | 13/24 | 2/12 | 0.925 | 0.0254 | 19.7 | 16.8 | +148% | adult_s101(n=21,0.977) adult_s202(n=24,0.971) bank_marketing_s101(n=18,0.971) bioresponse_s0(n=21,0.925) bioresponse_s1(n=21,0.930) bioresponse_s2(n=19,0.948) |
| kl_rho | 0.02 | 11/24 | 1/12 | 0.853 | 0.0775 | 21.8 | 18.4 | +163% | adult_s101(n=24,0.949) adult_s202(n=24,0.971) bank_marketing_s101(n=23,0.963) bioresponse_s0(n=24,0.853) bioresponse_s1(n=23,0.877) bioresponse_s2(n=21,0.931) |
| eps_sens | 0.005 | 24/24 | 12/12 | 0.989 | 0.0002 | 1.6 | 5.2 | +24% |  |
| eps_sens | 0.01 | 24/24 | 12/12 | 0.989 | 0.0004 | 3.9 | 9.0 | +50% |  |
| eps_sens | 0.02 | 24/24 | 12/12 | 0.985 | 0.0007 | 6.7 | 11.6 | +69% |  |
| eps_sens | 0.03 | 24/24 | 11/12 | 0.979 | 0.0013 | 8.6 | 12.4 | +84% | bioresponse_s0(n=13,0.979) |
| eps_sens | 0.05 | 24/24 | 6/12 | 0.971 | 0.0029 | 10.5 | 13.6 | +89% | bioresponse_s0(n=14,0.975) bioresponse_s1(n=14,0.972) bioresponse_s2(n=14,0.972) christine_s2(n=14,0.979) synth512_s1(n=14,0.972) synth512_s2(n=14,0.971) |
| eps_sens | 0.08 | 24/24 | 3/12 | 0.956 | 0.0061 | 12.3 | 16.0 | +128% | bioresponse_s0(n=17,0.969) bioresponse_s1(n=17,0.963) bioresponse_s2(n=17,0.962) christine_s0(n=16,0.973) christine_s1(n=15,0.974) christine_s2(n=15,0.973) |
| eps_sens | 0.12 | 22/24 | 3/12 | 0.869 | 0.0532 | 14.5 | 18.2 | +154% | bioresponse_s0(n=20,0.930) bioresponse_s1(n=19,0.940) bioresponse_s2(n=19,0.944) christine_s0(n=19,0.948) christine_s1(n=18,0.941) christine_s2(n=19,0.944) |
| kl_sens | 0.0005 | 24/24 | 11/12 | 0.979 | 0.0014 | 11.7 | 12.2 | +79% | bioresponse_s0(n=13,0.979) |
| kl_sens | 0.001 | 24/24 | 11/12 | 0.975 | 0.0029 | 13.5 | 13.3 | +89% | bioresponse_s0(n=14,0.975) |
| kl_sens | 0.002 | 22/24 | 7/12 | 0.969 | 0.0051 | 16.0 | 14.8 | +120% | bioresponse_s0(n=17,0.969) bioresponse_s1(n=15,0.972) bioresponse_s2(n=14,0.972) christine_s1(n=15,0.974) christine_s2(n=15,0.973) electricity_q8192(n=19,0.976) |
| kl_sens | 0.003 | 19/24 | 6/12 | 0.954 | 0.0071 | 17.5 | 15.6 | +130% | adult_s101(n=19,0.979) bioresponse_s0(n=18,0.959) bioresponse_s1(n=18,0.954) bioresponse_s2(n=14,0.972) christine_s0(n=15,0.972) christine_s1(n=15,0.974) |
| kl_sens | 0.005 | 17/24 | 6/12 | 0.940 | 0.0116 | 19.1 | 16.6 | +137% | adult_s101(n=22,0.979) bioresponse_s0(n=19,0.947) bioresponse_s1(n=19,0.940) bioresponse_s2(n=18,0.960) christine_s0(n=16,0.973) christine_s1(n=17,0.950) |
| kl_sens | 0.01 | 13/24 | 0/12 | 0.923 | 0.0144 | 21.3 | 18.2 | +143% | adult_s101(n=23,0.979) adult_s202(n=24,0.971) bank_marketing_s101(n=21,0.971) bioresponse_s0(n=19,0.947) bioresponse_s1(n=19,0.940) bioresponse_s2(n=19,0.944) |
| kl_sens | 0.02 | 12/24 | 0/12 | 0.853 | 0.0775 | 22.6 | 20.7 | +177% | adult_s101(n=24,0.949) adult_s202(n=24,0.971) adult_s303(n=23,0.975) bank_marketing_s101(n=23,0.963) bioresponse_s0(n=24,0.853) bioresponse_s1(n=23,0.895) |

Per run: largest n passing all gates (prefix), by head order; proxy error and mini-KL at that n and at n+1
| run | F | oracle n (rho) | oracle n (sens) | proxy@oracle / next (rho) | proxy@oracle / next (sens) |
|---|---|---|---|---|---|
| adult_s101 | 14 | 11 | 17 | 0.204 / 0.253; kl 0.0009 / 0.0011 | 0.175 / 0.190; kl 0.0018 / 0.0023 |
| adult_s202 | 14 | 19 | 22 | 0.320 / 0.327; kl 0.0037 / 0.0046 | 0.352 / 0.375; kl 0.0070 / 0.0084 |
| adult_s303 | 14 | 22 | 22 | 0.438 / 0.459; kl 0.0244 / 0.0283 | 0.368 / 0.391; kl 0.0175 / 0.0178 |
| bank_marketing_s101 | 16 | 15 | 18 | 0.315 / 0.327; kl 0.0050 / 0.0053 | 0.210 / 0.237; kl 0.0055 / 0.0059 |
| bank_marketing_s202 | 16 | 24 | 24 | 0.472 / nan; kl 0.0207 / nan | 0.472 / nan; kl 0.0207 / nan |
| bank_marketing_s303 | 16 | 24 | 20 | 0.533 / nan; kl 0.0107 / nan | 0.333 / 0.413; kl 0.0034 / 0.0055 |
| bioresponse_s0 | 1776 | 7 | 12 | 0.025 / 0.047; kl 0.0001 / 0.0003 | 0.022 / 0.027; kl 0.0003 / 0.0004 |
| bioresponse_s1 | 1776 | 8 | 13 | 0.055 / 0.078; kl 0.0005 / 0.0008 | 0.031 / 0.041; kl 0.0006 / 0.0011 |
| bioresponse_s2 | 1776 | 8 | 13 | 0.049 / 0.072; kl 0.0008 / 0.0015 | 0.028 / 0.036; kl 0.0005 / 0.0017 |
| christine_s0 | 1636 | 6 | 14 | 0.004 / 0.040; kl 0.0002 / 0.0018 | 0.056 / 0.064; kl 0.0011 / 0.0027 |
| christine_s1 | 1636 | 7 | 14 | 0.045 / 0.059; kl 0.0007 / 0.0013 | 0.042 / 0.068; kl 0.0009 / 0.0012 |
| christine_s2 | 1636 | 7 | 13 | 0.045 / 0.060; kl 0.0008 / 0.0011 | 0.029 / 0.042; kl 0.0003 / 0.0013 |
| covertype_q8192 | 54 | 13 | 14 | 0.120 / 0.155; kl 0.0014 / 0.0016 | 0.100 / 0.115; kl 0.0020 / 0.0028 |
| credit_default_s101 | 23 | 21 | 24 | 0.464 / 0.539; kl 0.0044 / 0.0094 | 0.546 / nan; kl 0.0102 / nan |
| credit_default_s202 | 23 | 15 | 22 | 0.266 / 0.321; kl 0.0023 / 0.0031 | 0.358 / 0.439; kl 0.0046 / 0.0090 |
| credit_default_s303 | 23 | 24 | 24 | 0.545 / nan; kl 0.0055 / nan | 0.545 / nan; kl 0.0055 / nan |
| electricity_q8192 | 8 | 10 | 16 | 0.146 / 0.227; kl 0.0007 / 0.0012 | 0.128 / 0.153; kl 0.0010 / 0.0013 |
| htru2_q8192 | 8 | 24 | 24 | 0.638 / nan; kl 0.0027 / nan | 0.638 / nan; kl 0.0027 / nan |
| jannis_q8192 | 54 | 11 | 14 | 0.084 / 0.084; kl 0.0015 / 0.0016 | 0.088 / 0.101; kl 0.0017 / 0.0019 |
| madelon_s0 | 500 | 20 | 20 | 0.217 / 0.268; kl 0.0065 / 0.0071 | 0.217 / 0.268; kl 0.0065 / 0.0071 |
| madelon_s1 | 500 | 17 | 19 | 0.134 / 0.207; kl 0.0026 / 0.0044 | 0.176 / 0.234; kl 0.0052 / 0.0070 |
| madelon_s2 | 500 | 19 | 19 | 0.193 / 0.264; kl 0.0031 / 0.0095 | 0.193 / 0.229; kl 0.0031 / 0.0054 |
| magic_q8192 | 10 | 18 | 21 | 0.387 / 0.445; kl 0.0028 / 0.0039 | 0.443 / 0.507; kl 0.0056 / 0.0073 |
| miniboone_q8192 | 50 | 19 | 19 | 0.335 / 0.426; kl 0.0043 / 0.0109 | 0.289 / 0.315; kl 0.0038 / 0.0048 |
| phishing_s101 | 30 | 24 | 24 | 0.443 / nan; kl 0.0309 / nan | 0.443 / nan; kl 0.0309 / nan |
| phishing_s202 | 30 | 20 | 23 | 0.364 / 0.369; kl 0.0089 / 0.0112 | 0.381 / 0.448; kl 0.0177 / 0.0268 |
| phishing_s303 | 30 | 22 | 23 | 0.443 / 0.459; kl 0.0331 / 0.0487 | 0.384 / 0.459; kl 0.0171 / 0.0485 |
| satimage_s101 | 36 | 14 | 15 | 0.167 / 0.191; kl 0.0020 / 0.0074 | 0.118 / 0.174; kl 0.0019 / 0.0024 |
| satimage_s202 | 36 | 16 | 16 | 0.184 / 0.199; kl 0.0053 / 0.0050 | 0.170 / 0.199; kl 0.0024 / 0.0050 |
| satimage_s303 | 36 | 19 | 18 | 0.306 / 0.361; kl 0.0103 / 0.0152 | 0.267 / 0.296; kl 0.0053 / 0.0063 |
| spambase_s101 | 57 | 17 | 23 | 0.463 / 0.531; kl 0.0175 / 0.0282 | 0.527 / 0.587; kl 0.0261 / 0.0366 |
| spambase_s202 | 57 | 18 | 22 | 0.461 / 0.542; kl 0.0154 / 0.0236 | 0.425 / 0.522; kl 0.0205 / 0.0359 |
| spambase_s303 | 57 | 21 | 23 | 0.533 / 0.558; kl 0.0243 / 0.0415 | 0.503 / 0.570; kl 0.0241 / 0.0380 |
| synth512_s0 | 512 | 10 | 13 | 0.042 / 0.072; kl 0.0035 / 0.0213 | 0.032 / 0.054; kl 0.0013 / 0.0078 |
| synth512_s1 | 512 | 9 | 13 | 0.032 / 0.038; kl 0.0009 / 0.0034 | 0.033 / 0.050; kl 0.0029 / 0.0060 |
| synth512_s2 | 512 | 7 | 12 | 0.011 / 0.033; kl 0.0001 / 0.0034 | 0.016 / 0.032; kl 0.0002 / 0.0054 |
