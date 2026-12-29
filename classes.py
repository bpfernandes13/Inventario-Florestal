import pandas as pd 
import numpy as np
import estatistica as est
import json

class InventarioFlorestal:
    def __init__(self, arquivo) -> None:
        self.bd_tabs: dict = pd.read_excel(arquivo, sheet_name=None)
        self.bd_main = self.bd_tabs['PlanCamp']
        self.bd_onwork: pd.DataFrame = self.bd_main.drop(columns=['VT-Ht (m3)','VT-Hf (m3)', 'Epífita', 'E'])
        self.crosstab: pd.DataFrame | None = None
        self.indexes: pd.DataFrame | None = None
        self.aggregation: pd.DataFrame | None = None
        self.horizontal_structure: pd.DataFrame | None = None

    @property
    def individuals(self) -> pd.DataFrame:
        return self.bd_onwork.drop_duplicates(subset=['Fitofisionomia', 'P', 'Nº'])

    @property
    def ua_names(self) -> list:
        return self.bd_main['P'].unique().tolist()

    @property
    def ua(self) -> int:
        return len(self.ua_names)

    @property
    def ni(self) -> pd.Series:
        return self.individuals['Identificação'].value_counts()

    @property
    def total_area(self) -> float:
        return self.bd_tabs['Amostragem'].iloc[0,0]

    @property
    def sampled_area(self) -> float:
        am = self.bd_tabs['Amostragem']
        comp, larg = am.iloc[2, 0], am.iloc[2, 1]
        return self.ua * comp * larg / 10000
        
    def volume(self) -> pd.DataFrame:
        df = self.bd_onwork

        df['DAP'] = est.dap(df['CAP'])
        df['AB'] = est.ab(df['DAP'])
        df['VT'] = est.vt(df['DAP'], df['Ht'])
        df['VC'] = est.vc(df['DAP'], df['Hf'])
        df['VCp'] = df['VT'] - df['VC']

        return self.bd_onwork


    def floristic(self) -> pd.DataFrame:
        with open('familias.json', 'r', encoding='utf-8') as f:
            families = json.load(f)

        self.bd_onwork['Familia'] = self.bd_onwork['Identificação'].map(families)

        crosstab_sp = pd.crosstab(self.individuals['Identificação'], self.individuals['P'], margins=True, margins_name='Total')
        crosstab_sp['Total'] = crosstab_sp[self.ua_names].sum(axis=1)
        self.crosstab = crosstab_sp

        N = self.ni.sum()
        S = len(self.ni)
        count = self.ni.to_numpy()
        H = (N * np.log(N) - np.sum(count * np.log(count))) / N
        C = (self.ni * (self.ni - 1)).sum() / (N * (N - 1))
        J = H / np.log(S)
        QM = S / N
        floristic_index = pd.DataFrame({
        'Indice': [
            'Número de indivíduos (N)',
            'Número de espécies (S)',
            "Shannon-Weaver (H')",
            'Simpson - dominância (C)',
            'Simpson - diversidade (1-C)',
            'Pielou (J)',
            'Jentsch (QM)',
        ],
        'Valor': [N, S, H, C, 1 - C, J, QM],
        })

        self.bd_onwork = self.bd_onwork[['Fitofisionomia', 'Estrato', 'P', 'Nº', 'F', 'CAP', 'DAP', 'Hf', 'Ht', 'Identificação',
                                          'Familia', 'AB', 'VT', 'VC', 'VCp']]

        self.indexes = floristic_index
        return self.crosstab
        

    def sp_aggregation(self) -> None:
        if self.crosstab is None:
            raise RuntimeError('Rode floristica() antes.')

        tab = self.crosstab.drop('Total')[self.ua_names]   # espécies x parcelas

        # Índice de MacGuinnes
        fi = est.fi(tab, self.ua)
        di = est.di(fi).replace(np.inf, np.nan)
        Di = est.Di(self.ni, self.ua)
        iga = est.iga(Di, di)

        # Índice de Fracker e Brischle
        ki = est.ki(Di, di)

        # Índice de Payandeh
        Si2 = tab.var(axis=1)
        mi = tab.mean(axis=1)
        pi = Si2 / mi

        aggregation = pd.DataFrame({
            'Fi': fi, 'Di': Di, 'di': di, 'IGA': iga,
            'ki': ki, 'Si2': Si2, 'Mi': mi, 'Pi': pi,
            })

        self.aggregation = aggregation.reset_index()


# Estrutura Horizontal
    def horizontal_structure_function(self) -> None:
        if self.crosstab is None:
            raise RuntimeError('Rode floristica() antes.')

        DAi = est.da(self.ni, self.sampled_area)
        DRi = est.dri(DAi, self.ni, self.sampled_area)
        DoA = est.doa(self.bd_onwork, self.sampled_area)
        DoR = est.dor(DoA)
        tab = self.crosstab.drop('Total')[self.ua_names]
        FAi = est.fai(tab, self.ua)
        FRi = est.fri(FAi)
        Vi = est.vi(DRi, DoR, FRi)
        Vc = est.cover_value(DRi, DoR)

        horizontal_str = pd.DataFrame({
                'DAi': DAi, 'DRi': DRi,
                'DoA': DoA, 'DoR': DoR,
                'FAi': FAi, 'FRi': FRi,
                'VI': Vi, 'VI%': Vi / 3,
                'VC': Vc, 'VC%': Vc / 2
        })
        
        self.horizontal_structure = horizontal_str.sort_values('VI', ascending=False).reset_index()


    def export(self, arquivo: str = 'PlanilhaTrabalhada.xlsx') -> None:
        if self.indexes is None or self.crosstab is None or self.aggregation is None or self.horizontal_structure is None:
            raise RuntimeError('Rode a florística e a agregação antes.')
        with pd.ExcelWriter(arquivo) as w:
            self.bd_onwork.to_excel(w, sheet_name='Dados', index=False)
            self.indexes.to_excel(w, sheet_name='IndiceDivers', index=False)
            self.crosstab.to_excel(w, sheet_name='TabDinam', index=True)
            self.aggregation.to_excel(w, sheet_name='Indice Agreg.', index=False)
            self.horizontal_structure.to_excel(w, sheet_name='Est. Horizont', index=False)



    def start_statistics(self) -> None:
        self.volume()
        self.floristic()
        self.sp_aggregation()
        self.horizontal_structure_function()
        self.export()

if __name__ == '__main__':
    test = InventarioFlorestal('Campo IRMAFER.xlsx')
    test.volume()
    test.floristic()
    print(test.crosstab)
