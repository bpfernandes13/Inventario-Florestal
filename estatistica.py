import numpy as np
import pandas as pd # type: ignore


# Diâmetro, AB e Volume
def dap(cap: pd.Series) -> pd.Series:
    return cap / np.pi

def ab(dap: pd.Series) -> pd.Series:
    return (dap ** 2) * np.pi / 40000

def vt(dap: pd.Series, ht: pd.Series) -> pd.Series:
    return 0.00007423 * (dap ** 1.707348) * (ht ** 1.16873)

def vc(dap: pd.Series, hf: pd.Series) -> pd.Series:
    return 0.00003857 * (dap ** 1.70764) * (hf ** 1.32032)

# Índice de MacGuinnes
def density(total: pd.Series, ua: int) -> pd.Series:
    return total.drop('Total', errors='ignore') / ua

def fi(matrix: pd.DataFrame, ua: int) -> pd.Series:
    return (matrix > 0).sum(axis=1) / ua

def di(fi: pd.Series) -> pd.Series:
    return pd.Series(-np.log(1 - fi))

def iga(Di: pd.Series, di: pd.Series) -> pd.Series:
    return Di / di

def Di(ni: pd.Series, ua: int) -> pd.Series:
    return ni / ua

# Índice de Fracker e Brischle
def ki(Di: pd.Series, di: pd.Series) -> pd.Series:
    return (Di - di) / (di ** 2)

def da(ind: pd.Series, area: float) -> pd.Series:
    return ind / area

def dri(da: pd.Series, ni: pd.Series, area: float) -> pd.Series:
    def dta(ni: pd.Series, area: float) -> float:
        return ni.sum() / area
    return da/dta(ni,area)*100

def doa(data: pd.DataFrame, area: float) -> pd.Series:
    ab = data.groupby('Identificação')['AB'].sum()
    return ab/area

def dor(doa: pd.Series) -> pd.Series:
    return doa / doa.sum() * 100

def fai(tab: pd.DataFrame, ua: float) -> pd.Series:
    return (tab>0).sum(axis=1) / ua * 100

def fri(fai: pd.Series) -> pd.Series:
    return fai / fai.sum() * 100

def vi(dri: pd.Series, dor: pd.Series, fri: pd.Series) -> pd.Series:
    return dri + dor + fri

def cover_value(dri: pd.Series, dor: pd.Series) -> pd.Series:
    return dri + dor