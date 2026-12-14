\# Qərar jurnalı (ID: 2026201128)



\## 1. Boş məbləğ (166 sətir)

\- Qərar: sil.

\- Rədd edilən alternativ: median (33.19) ilə doldurmaq.

\- Səbəb: doldurulmuş rəqəm real sifariş deyil, gəlir cəmini süni dəyişir. Itki yalnız 166 sətirdir.



\## 2. Mənfi məbləğ (296 sətir)

\- Qərar: sil.

\- Rədd edilən alternativ: abs() ilə müsbət etmək.

\- Səbəb: status sütunu geri qaytarma göstərmir, ona görə işarəni düzəltmək uydurma olardı.



\## 3. Outlier (107 sətir)

\- Qərar: log-şkalada Q3+3\*IQR (hədd 1475.67) ilə sil.

\- Rədd edilən alternativ: adi IQR (hədd 170.56), bu 1299 sətir silərdi, 1192-si normal sifariş.

\- Başqa alternativ: saxlamaq. Rədd, çünki ən kiçik outlier 2650.00, qalanlarda maksimum 664.82 və gəlir cəmini kəskin şişirdir.



\## 4. Gələcək tarix (130 sətir)

\- Qərar: 31.12.2026-dan sonrakı tarixləri sil.

\- Rədd edilən alternativ: sərhəd kimi bu günü (14.12.2026) götürmək.

\- Səbəb: data bütün 2026-nı əhatə edir, bu günü götürsəm 15-31 dekabr sifarişləri də silinərdi.



\## 5. Müştərisi tapılmayan sifarişlər (846 sətir)

\- Qərar: analitikadan çıxar.

\- Rədd edilən alternativ: şəhər = "Naməlum" ilə saxlamaq.

\- Səbəb: şəhər bilinmir, pivotda uydurma kateqoriya yaranardı. Bunun xərci 37118.43 gəlirdir (təxminən 1.35%).



\## 6. Boş email (82 müştəri)

\- Qərar: toxunma, boş saxla.

\- Rədd edilən alternativ: user<id>@mail.az kimi doldurmaq.

\- Səbəb: email təhlildə istifadə olunmur, uydurma email zərərlidir.



\## 7. 1-ci və 2-ci sifariş arasındakı gün (b)

\- Qərar: bütün statuslar daxil.

\- Rədd edilən alternativ: yalnız completed.

\- Səbəb: tapşırıq status filtrini yalnız (a) üçün göstərir.

