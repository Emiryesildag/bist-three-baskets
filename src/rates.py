"""
TL PARA PİYASASI FONU (PPF) GETİRİSİ İÇİN YAKLAŞIK SERİ, 2004-2025

Kaynak: TCMB "Merkez Bankası Faiz Oranları" tabloları
  - Gecelik (O/N) borçlanma / borç verme faizleri
  - Bir hafta vadeli repo faizi (Mayıs 2010'dan itibaren politika faizi)
  - 2025 PPK basın duyuruları

PPF getirisine yaklaşım (varsayım, raporda kısıt olarak yazılır):
  - 20.05.2010 öncesi : gecelik borçlanma faizi (o dönemin politika faizi)
  - 20.05.2010 - 31.05.2018 ("faiz koridoru" dönemi): (1 hafta repo + gecelik borç verme) / 2
    Bu dönemde fiili fonlama maliyeti repo faizinin üstündeydi.
  - 01.06.2018 sonrası : 1 hafta repo (politika faizi)
  - 20.03.2025 - 17.04.2025 : %46 (repo ihaleleri durduruldu, fonlama gecelik borç verme faizinden)
  - Yıllık %1 fon yönetim ücreti düşülür.
"""
import pandas as pd

# Gecelik borçlanma, borç verme (%)
ON = """05.02.2004 24.00 29.00
17.03.2004 22.00 27.00
08.09.2004 20.00 24.00
20.12.2004 18.00 22.00
11.01.2005 17.00 21.00
09.02.2005 16.50 20.50
09.03.2005 15.50 19.50
11.04.2005 15.00 19.00
10.05.2005 14.50 18.50
09.06.2005 14.25 18.25
11.10.2005 14.00 18.00
09.11.2005 13.75 17.75
09.12.2005 13.50 17.50
02.01.2006 13.50 16.50
28.04.2006 13.25 16.25
08.06.2006 15.00 18.00
26.06.2006 17.25 20.25
28.06.2006 17.25 22.25
21.07.2006 17.50 22.50
14.09.2007 17.25 22.25
17.10.2007 16.75 21.50
15.11.2007 16.25 20.75
14.12.2007 15.75 20.00
18.01.2008 15.50 19.50
15.02.2008 15.25 19.25
16.05.2008 15.75 19.75
17.06.2008 16.25 20.25
18.07.2008 16.75 20.25
23.10.2008 16.75 19.75
20.11.2008 16.25 18.75
19.12.2008 15.00 17.50
16.01.2009 13.00 15.50
20.02.2009 11.50 14.00
20.03.2009 10.50 13.00
17.04.2009 9.75 12.25
15.05.2009 9.25 11.75
17.06.2009 8.75 11.25
17.07.2009 8.25 10.75
19.08.2009 7.75 10.25
18.09.2009 7.25 9.75
16.10.2009 6.75 9.25
20.11.2009 6.50 9.00
17.09.2010 6.25 8.75
15.10.2010 5.75 8.75
12.11.2010 1.75 8.75
17.12.2010 1.50 9.00
05.08.2011 5.00 9.00
21.10.2011 5.00 12.50
22.02.2012 5.00 11.50
19.09.2012 5.00 10.00
19.10.2012 5.00 9.50
21.11.2012 5.00 9.00
23.01.2013 4.75 8.75
20.02.2013 4.50 8.50
27.03.2013 4.50 7.50
17.04.2013 4.00 7.00
17.05.2013 3.50 6.50
24.07.2013 3.50 7.25
21.08.2013 3.50 7.75
29.01.2014 8.00 12.00
18.07.2014 7.50 12.00
28.08.2014 7.50 11.25
25.02.2015 7.25 10.75
25.03.2016 7.25 10.50
21.04.2016 7.25 10.00
25.05.2016 7.25 9.50
22.06.2016 7.25 9.00
20.07.2016 7.25 8.75
24.08.2016 7.25 8.50
23.09.2016 7.25 8.25
25.11.2016 7.25 8.50
25.01.2017 7.25 9.25
01.06.2018 15.00 16.50"""

# Bir hafta vadeli repo (%)
REPO = """20.05.2010 7.00
17.12.2010 6.50
21.01.2011 6.25
05.08.2011 5.75
19.12.2012 5.50
17.04.2013 5.00
17.05.2013 4.50
29.01.2014 10.00
23.05.2014 9.50
25.06.2014 8.75
18.07.2014 8.25
21.01.2015 7.75
25.02.2015 7.50
25.11.2016 8.00
01.06.2018 16.50
08.06.2018 17.75
14.09.2018 24.00
26.07.2019 19.75
13.09.2019 16.50
25.10.2019 14.00
13.12.2019 12.00
17.01.2020 11.25
20.02.2020 10.75
18.03.2020 9.75
23.04.2020 8.75
22.05.2020 8.25
25.09.2020 10.25
20.11.2020 15.00
25.12.2020 17.00
19.03.2021 19.00
24.09.2021 18.00
22.10.2021 16.00
19.11.2021 15.00
17.12.2021 14.00
19.08.2022 13.00
23.09.2022 12.00
21.10.2022 10.50
25.11.2022 9.00
24.02.2023 8.50
23.06.2023 15.00
21.07.2023 17.50
25.08.2023 25.00
22.09.2023 30.00
27.10.2023 35.00
24.11.2023 40.00
22.12.2023 42.50
26.01.2024 45.00
22.03.2024 50.00
27.12.2024 47.50
24.01.2025 45.00
07.03.2025 42.50
20.03.2025 46.00
18.04.2025 46.00
25.07.2025 43.00
12.09.2025 40.50
24.10.2025 39.50
12.12.2025 38.00"""
# Not: 20.03.2025 satırı repo değil, fiili fonlama faizi (gecelik borç verme %46).

FEE = 0.01
CORRIDOR = ("2010-05-20", "2018-05-31")


def _parse(txt, ncol):
    rows = [l.split() for l in txt.strip().splitlines()]
    idx = pd.to_datetime([r[0] for r in rows], dayfirst=True)
    return pd.DataFrame([[float(x) / 100 for x in r[1:1 + ncol]] for r in rows], index=idx)


def policy_proxy(index: pd.DatetimeIndex) -> pd.Series:
    """Her gün için PPF'nin brüt yıllık faiz yaklaşığı (ücret öncesi)."""
    on = _parse(ON, 2)
    repo = _parse(REPO, 1)[0]
    full = index.union(on.index).union(repo.index)
    on_b = on[0].reindex(full).ffill()
    on_l = on[1].reindex(full).ffill()
    rp = repo.reindex(full).ffill()
    rate = on_b.copy()
    a, b = pd.Timestamp(CORRIDOR[0]), pd.Timestamp(CORRIDOR[1])
    mid = (full >= a) & (full <= b)
    rate[mid] = (rp[mid] + on_l[mid]) / 2
    rate[full > b] = rp[full > b]
    return rate.reindex(index)


def ppf_daily_returns(index: pd.DatetimeIndex) -> pd.Series:
    """Bir önceki işlem gününden bu yana PPF'nin TL getirisi (takvim günü bazında bileşik)."""
    rate = policy_proxy(index) - FEE
    days = index.to_series().diff().dt.days.fillna(1)
    return (1 + rate) ** (days / 365) - 1
