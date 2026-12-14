# Həftə 2 — REPORT (ID: 2026201128)



## 1. Sətir sayları



| Mərhələ | Sifarişlər | Müştərilər |

|---|---|---|

| Başlanğıc (xam) | 61505 | 2144 |

| Dublikatlardan sonra | 61128 | 2128 |

| Təmizləmədən sonra | 60429 | 2128 |

| Müştərisi tapılmayanlar çıxarıldıqdan sonra (merged) | 59583 | - |



Başlanğıcdan sona sifariş fərqi: 61505 - 59583 = 1922 sətir (377 + 166 + 296 + 107 + 130 + 846).



## 2. Atılan sətir qrupları və səbəbi



| Addım | Sətir | Səbəb |

|---|---|---|

| Sifariş dublikatları | 377 | Tam eyni sətirlər, eyni sifariş iki dəfə sayılardı |

| Boş məbləğ (N/A) | 166 | Doldurmaq uydurma rəqəm yaradardı, gəlir hesabatını təhrif edərdi |

| Mənfi məbləğ | 296 | Status ilə əlaqəsi yoxdur, geri qaytarma deyil, xəta kimi qiymətləndirildi |

| Outlier (×500) | 107 | Log-şkalada Q3+3*IQR həddindən (1475.67) yuxarı |

| Gələcək tarix (2027) | 130 | Datanın dövrü 2026-dır, sərhəd 31.12.2026 |

| Müştərisi tapılmayan | 846 | customer_id 2129-2158 müştəri cədvəlində yoxdur, şəhər bilinmir |

| Müştəri dublikatları | 16 | Tam eyni müştəri sətirləri, birləşdirmədə sifarişləri çoxaldardı |



## 3. Altı keyfiyyət ölçüsü



| Ölçü | Problem | Say |

|---|---|---|

| Tamlıq | amount boş (N/A) | 166 |

| Tamlıq | email boş (müştərilər, dublikatsız) | 82 (saxlanıldı) |

| Unikallıq | sifariş / müştəri dublikatı | 377 / 16 |

| Düzgünlük | mənfi məbləğ | 296 |

| Ardıcıllıq | status registri (Completed) / şəhər yazılışı / telefon formatı | 15137 / 1240 / 2128 |

| Vaxtında olma | 2027 tarixi | 130 |

| Dəqiqlik | outlier (məbləğ >= 2650) | 107 |



Hamısı datada tapıldı.



## 4. Outlier əsası



Outlier-ləri sildim. Məbləğlər lognormal paylanıb (median 33.19). Silinən 107 sətirdə ən kiçik məbləğ 2650.00, qalanlarda ən böyük məbləğ 664.82-dir, yəni hədd (1475.67) ilə iki qrup arasında geniş boşluq var. Bu, normal sifarişlərin yox, ×500 xətasının silindiyini göstərir. Adi IQR (Q3+3*IQR = 170.56) isə 1299 sətir silərdi və onların 1192-si normal sifariş olardı. Ona görə log-şkala seçdim.



## 5. Birləşdirmə



validate="m:1" xəta vermədi (müştəri ID təkrarı 0). Nəticə: both 59583, left_only 846, right_only 0. Müştərisi tapılmayan 30 unikal ID (2129-2158) və məbləği 37118.43 (bütün gəlirin təxminən 1.35%). Bu sifarişlər analitikadan çıxarıldı.



## 6. Analitika (completed sifarişlər)



- (a) Şəhər x ay pivotu: pivot_city_month.csv

- (b) 1-ci və 2-ci sifariş arasındakı günlərin medianı: 8.0 gün (2128 müştəri, bütün statuslar)

- (c) Ən gəlirli ay: fevral (117256.88). Ən gəlirli şəhər: Bakı (348283.88). Ən gəlirli şəhər-ay: Bakı, oktyabr (31538.88).



## 7. pandas və Polars



Təmizləmə + 4(a), 3 ölçmənin medianı:

- pandas: 0.123 san

- Polars (lazy): 0.051 san

- Fərq: 2.4 dəfə



Nəticələr eynidir: bütün şəhər-ay cütləri üst-üstə düşür, ən böyük fərq 0.0. Data kiçik olduğu üçün fərq mütləq qiymətdə milisaniyələrdir və ölçmədən ölçməyə dəyişir (başqa işlətmədə 3.1 dəfə çıxdı). explain() çıxışında amount > 0 və boş məbləğ filtri CSV oxunarkən tətbiq olunur (SELECTION), lazımsız sütunlar oxunmur (projection). Pivot lazy API-də yoxdur, collect()-dən sonra edildi. Polars-da quantile üçün interpolation="linear" yazdım, standart "nearest" pandas ilə fərqli hədd verərdi.



## 8. Sınadığım məsləhətlər



- df.sample(15, random_state=1): 01_explore.py-də işlətdim, təsadüfi sətirlərdə status yazılış fərqini (completed və Completed) gördüm.

- unicodedata.normalize("NFC", s): norm_city funksiyasında istifadə olunub, şəhər adlarını müqayisədən əvvəl eyni Unicode formasına gətirir.

- lf.explain(optimized=True): 05_polars.py çıxışında amount > 0 və boş məbləğ filtri CSV oxunarkən tətbiq olunur (SELECTION sətri).

