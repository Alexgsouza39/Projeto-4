"""MIT License (c) 2025 Alex Guariroba de Souza — see LICENSE"""

"""
MIT License (see LICENSE file)
Copyright (c) 2025 Alex Guariroba de Souza

This file is part of the Relatório de Produção app.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from datetime import datetime
import pandas as pd
import re
from decimal import Decimal, ROUND_HALF_UP
import sys

def resource_path(relative_path: str) -> Path:
    if getattr(sys, 'frozen', False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).parent
    return base / relative_path


def formatar_tempo(tempo_dec):
    if tempo_dec <= 0:
        return "00:00:00"
    tempo_dec = abs(float(tempo_dec))
    horas = int(tempo_dec)
    minutos_totais = (tempo_dec - horas) * 60
    minutos = int(minutos_totais)
    segundos = int(round((minutos_totais - minutos) * 60))
    # Tratar segundo = 60 (overflow)
    if segundos == 60:
        segundos = 0
        minutos += 1
    if minutos == 60:
        minutos = 0
        horas += 1
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"


def parse_time_to_decimal(time_str: str) -> float:
    """Converte string 'HH:MM' ou 'HH:MM:SS' em horas decimais (float).
    Se receber um número decimal (ex: '4.5'), tenta converter diretamente.
    Retorna 0.0 para entradas vazias ou inválidas.
    Usa Decimal para máxima precisão interna.
    """
    if time_str is None:
        return 0.0
    s = str(time_str).strip()
    if not s:
        return 0.0
    # aceita formatos com dois pontos
    if ':' in s:
        parts = s.split(':')
        try:
            h = Decimal(parts[0]) if parts[0] != '' else Decimal('0')
            m = Decimal(parts[1]) if len(parts) > 1 and parts[1] != '' else Decimal('0')
            sec = Decimal(parts[2]) if len(parts) > 2 and parts[2] != '' else Decimal('0')
            resultado = h + m/Decimal('60') + sec/Decimal('3600')
            return float(resultado)
        except Exception:
            return 0.0
    # tenta interpretar como decimal com ponto ou vírgula
    try:
        s2 = s.replace(',', '.')
        return float(Decimal(s2))
    except Exception:
        return 0.0


def limpar_string_para_arquivo(texto):
    texto_limpo = re.sub(r'[^a-zA-Z0-9_.-]', '_', str(texto).strip())
    texto_limpo = re.sub(r'_+', '_', texto_limpo)
    return texto_limpo.strip('_')


MAPEAMENTO_CT = {
    1: "TEX24", 2: "TEX25", 3: "TEX26", 4: "TEX25", 5: "TEX28",
    6: "TEX21", 7: "TEX20", 8: "TEX19", 9: "TEX04",
    10: "TEX05",
    11: "TEX06"
}

MAPEAMENTO_CORDAS = {
    1: 1, 2: 2, 3: 2, 4: 4, 5: 4,
    6: 4, 7: 4, 8: 6, 9: 6, 10: 2, 11: 4
}

PESO_FIXO_M10 = 350.0
PESO_FIXO_M11 = 600.0


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        # Visual moderno: tema base, fontes e espaçamentos
        style = ttk.Style(self)
        try:
            style.theme_use('alt')
        except Exception:
            pass
        default_font = ("Segoe UI", 10, 'italic', 'normal')
        style.configure('.', font=("Segoe UI", 9, 'normal'), background="#d7e6ff", anchor='center', padding=6)
        style.configure('Treeview', rowheight=30, font=("Segoe UI", 9, 'normal'))
        style.configure('Treeview.Heading', font=("Segoe UI", 11, 'bold'))
        style.configure('Accent.TButton', font=("Segoe UI", 8, 'normal'), anchor='center', padding=6)
        style.configure('Card.TLabelframe', font=("Segoe UI", 15, 'italic'), background="#242424", borderwidth=10, relief="solid", padding=10)
        style.configure('TLabel', font=("Segoe UI", 9, 'normal'), background="#e3edfe", anchor='center', padding=6)

        self.title("Relatório Taxas de Produção Tinturaria")
        self.geometry("1100x720")
        self.configure(padx=8, pady=8, bg="#faf6df")

        self._build_inputs()
        self._build_machines_frame()
        self._build_actions()
        self._build_treeview()

    def _build_inputs(self):
        frame = ttk.LabelFrame(self,  text="Dados do Produto", style='Card.TLabelframe')
        frame.grid(row=0, column=0,  sticky="ew")

        ttk.Label(frame, width=15, text="Artigo:").grid(row=0, column=0, sticky="w")
        self.entry_artigo = ttk.Entry(frame, width=12)
        self.entry_artigo.grid(row=0, column=1, sticky="w", pady=6, padx=4)

        ttk.Label(frame, width=10, text="Cor:").grid(row=0, column=2, sticky="w")
        self.entry_cor = ttk.Entry(frame, width=8)
        self.entry_cor.grid(row=0, column=3, sticky="w", padx=4)

        ttk.Label(frame, width=10, text="Descrição:").grid(row=0, column=4, sticky="w")
        self.entry_desc = ttk.Entry(frame, width=30)
        self.entry_desc.grid(row=0, column=5, sticky="w", padx=4)
        
        ttk.Label(frame, text="Gramatura (g/m):").grid(row=0, column=6, sticky="w", padx=15)
        self.entry_gram = ttk.Entry(frame, width=8)
        self.entry_gram.grid(row=0, column=7, sticky="w")

        ttk.Label(frame, width=15,text="Peça (m):").grid(row=1, column=0, sticky="w", pady=6)
        self.entry_comp = ttk.Entry(frame, width=12)
        self.entry_comp.grid(row=1, column=1, sticky="w", pady=6, padx=4)

        ttk.Label(frame, width=10, text="Nº Rolos:").grid(row=1, column=2, sticky="w")
        self.entry_rolos = ttk.Entry(frame, width=8)
        self.entry_rolos.grid(row=1, column=3, sticky="w", padx=6)

        ttk.Label(frame, text="Nº Cordas:").grid(row=1, column=4, sticky="w")
        self.entry_corpos = ttk.Entry(frame, width=8)
        self.entry_corpos.grid(row=1, column=5, sticky="w", padx=6)

    def _build_machines_frame(self):
        frame = ttk.LabelFrame(self, text="Tempos por Máquina (HH:MM ou Decimal)", style='Card.TLabelframe')
        frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)

        self.machine_vars = {}
        col = 0
        row = 0
        for i in range(1, 12):
            label = f"{MAPEAMENTO_CT[i]} (M{i:02d}):"
            ttk.Label(frame, text=label).grid(row=row, column=col*2, sticky="w", padx=2, pady=2)
            var = tk.StringVar(value="00:00")
            entry = ttk.Entry(frame, textvariable=var, width=8)
            entry.grid(row=row, column=col*2 + 1, sticky="w", padx=2, pady=2)
            self.machine_vars[i] = var
            col += 1
            if col >= 4:
                col = 0
                row += 1

    def _build_actions(self):
        frame = ttk.Frame(self)
        frame.grid(row=2, column=0, sticky="ew", padx=5, pady=8)

        btn_calc = ttk.Button(frame, text="Calcular", command=self.calcular, style='Accent.TButton')
        btn_calc.grid(row=0, column=0, padx=3)

        btn_export = ttk.Button(frame, text="Exportar CSV", command=self.exportar, style='Accent.TButton')
        btn_export.grid(row=0, column=1, padx=3)

        btn_clear = ttk.Button(frame, text="Limpar", command=self.limpar, style='Accent.TButton')
        btn_clear.grid(row=0, column=2, padx=3)

    def _build_treeview(self):
        cols = ["Maquina", "Cordas", "Metragem(m)", "Peso(kg)", "Gramatura(g/m)", "Tempo(Dec)", "Tempo(Horas)", "Taxa Prod.", "Unidade"]
        frame = ttk.Frame(self)
        frame.grid(row=3, column=0, sticky="nsew")
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(frame, columns=cols, show='headings', selectmode='browse')
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=100, anchor='center')

        # Linhas alternadas para visual mais moderno
        self.tree.tag_configure('odd', background="#d3e1c0")
        self.tree.tag_configure('even', background="#c8cad4")

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

    def limpar(self):
        for widget in [self.entry_artigo, self.entry_cor, self.entry_desc, self.entry_comp, self.entry_rolos, self.entry_corpos, self.entry_gram]:
            widget.delete(0, tk.END)
        for v in self.machine_vars.values():
            v.set('0')
        for item in self.tree.get_children():
            self.tree.delete(item)

    def calcular(self):
        try:
            artigo = self.entry_artigo.get().strip()
            cor = self.entry_cor.get().strip()
            descricao = self.entry_desc.get().strip()
            comp_rolo = float(self.entry_comp.get())
            num_rolos = int(self.entry_rolos.get())
            num_corpos = int(self.entry_corpos.get())
            gramatura = float(self.entry_gram.get())
        except Exception:
            messagebox.showerror("Erro", "Preencha corretamente os campos numéricos.")
            return

        # Validações adicionais de segurança/saneamento
        if comp_rolo <= 0:
            messagebox.showerror("Erro", "Comprimento do rolo deve ser maior que zero.")
            return
        if num_rolos < 0 or num_corpos < 0:
            messagebox.showerror("Erro", "Nº de rolos/corpos não pode ser negativo.")
            return
        if gramatura <= 0:
            messagebox.showerror("Erro", "Gramatura deve ser maior que zero.")
            return

        tempos = {}
        tempos_hh = {}
        for i, var in self.machine_vars.items():
            raw = var.get().strip()
            tempo_dec = parse_time_to_decimal(raw)
            tempos[i] = tempo_dec
            tempos_hh[i] = formatar_tempo(tempo_dec)

        tabela = []
        for i in range(1, 12):
            tempo_dec = tempos.get(i, 0.0)
            num_cordas = MAPEAMENTO_CORDAS[i]
            
            # Usar Decimal para cálculos de produção com alta precisão
            comp_rolo_dec = Decimal(str(comp_rolo))
            num_rolos_dec = Decimal(str(num_rolos))
            num_corpos_dec = Decimal(str(num_corpos))
            num_cordas_dec = Decimal(str(num_cordas))
            gramatura_dec = Decimal(str(gramatura))
            tempo_dec_decimal = Decimal(str(tempo_dec))
            
            prod_metros_calculada_dec = comp_rolo_dec * num_rolos_dec * num_corpos_dec * num_cordas_dec

            # Tratamento especial para M10 e M11: peso fixo e metragem calculada a partir do peso
            if i == 10:
                peso_kg_dec = Decimal(str(PESO_FIXO_M10))
                prod_metros_reporte_dec = (peso_kg_dec * Decimal('1000')) / gramatura_dec if gramatura_dec > 0 else Decimal('0')
            elif i == 11:
                peso_kg_dec = Decimal(str(PESO_FIXO_M11))
                prod_metros_reporte_dec = (peso_kg_dec * Decimal('1000')) / gramatura_dec if gramatura_dec > 0 else Decimal('0')
            else:
                peso_kg_dec = (prod_metros_calculada_dec * gramatura_dec) / Decimal('1000')
                prod_metros_reporte_dec = prod_metros_calculada_dec

            # Cálculo preciso de taxa de produção
            # Taxa de produção em m/h para todas as máquinas quando houver tempo
            if tempo_dec > 0:
                # usar metragem reportada (para M10/M11 vem do peso fixo)
                taxa_prod_dec = prod_metros_reporte_dec / tempo_dec_decimal
                unidade = "m/h"
            else:
                taxa_prod_dec = Decimal('0')
                unidade = "-"

            tabela.append({
                "ID_TEX": MAPEAMENTO_CT[i],
                "Maquina": f"M{i:02d} - {MAPEAMENTO_CT[i]}",
                "Cordas": num_cordas,
                "Metragem(m)": float(prod_metros_reporte_dec),
                "Peso(kg)": float(peso_kg_dec),
                "Gramatura(g/m)": float(gramatura_dec),
                "Tempo(Dec)": tempo_dec,
                "Tempo(Horas)": tempos_hh.get(i, formatar_tempo(tempo_dec)),
                "Taxa Prod.": round(float(taxa_prod_dec), 2),
                "Unidade": unidade
            })

        # Preenche treeview com maior precisão
            numeric_cols = {"Metragem(m)", "Peso(kg)", "Gramatura(g/m)", "Tempo(Dec)", "Taxa Prod."}
        for item in self.tree.get_children():
            self.tree.delete(item)
        for idx, row in enumerate(tabela):
            values = []
            for c in self.tree['columns']:
                v = row.get(c, "")
                if c in numeric_cols:
                    try:
                        val_float = float(v)
                        # Usar maior precisão para Taxa Prod.
                        if c == "Taxa Prod.":
                            values.append(f"{val_float:.2f}")
                        else:
                            values.append(f"{val_float:.2f}")
                    except Exception:
                        values.append(v)
                else:
                    values.append(v)
            tag = 'even' if idx % 2 == 0 else 'odd'
            self.tree.insert('', tk.END, values=values, tags=(tag,))

        # Guarda último DataFrame para exportação
        self.last_df = pd.DataFrame(tabela)
        self.last_meta = {"artigo": artigo, "cor": cor, "Descrição": descricao}

        messagebox.showinfo("OK", "Cálculo concluído e tabela exibida.")

    def exportar(self):
        if not hasattr(self, 'last_df') or self.last_df is None:
            messagebox.showwarning("Aviso", "Gere o relatório primeiro (clique em Calcular).")
            return

        # Pergunta por pasta ou arquivo
        destino_arquivo = filedialog.asksaveasfilename(
            defaultextension='.csv',
            filetypes=[('CSV files', '*.csv'), ('All files', '*.*')],
            initialfile=f"Relatorio_TX_Produção_{limpar_string_para_arquivo(self.last_meta.get('artigo',''))}_{limpar_string_para_arquivo(self.last_meta.get('cor',''))}_{limpar_string_para_arquivo(self.last_meta.get('Descrição',''))}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            title='Salvar relatório como'
        )

        if not destino_arquivo:
            return

        try:
            path = Path(destino_arquivo)
            # Evita salvar em diretórios de sistema comuns (Windows) por segurança
            blocked_dirs = [Path(r"C:\\Windows"), Path(r"C:\\Program Files"), Path(r"C:\\Program Files (x86)")]
            parent_resolved = path.parent.resolve()
            if any(str(parent_resolved).startswith(str(b)) for b in blocked_dirs):
                messagebox.showerror("Erro", f"Salvar em {parent_resolved} não é permitido.")
                return
            if not path.parent.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
            # Garante que a metragem de M10/M11 esteja presente no CSV
            df_to_save = self.last_df.copy()
            metr_col = 'Metragem(m)'
            peso_col = 'Peso(kg)'
            gram_col = 'Gramatura(g/m)'
            unidade_col = 'Unidade'
            if metr_col in df_to_save.columns and peso_col in df_to_save.columns and gram_col in df_to_save.columns:
                # Se metragem estiver ausente/zero, mas houver peso e gramatura, calcula metragem a partir do peso
                mask = (df_to_save[metr_col].isnull() | (df_to_save[metr_col] == 0)) & (df_to_save[peso_col].notna()) & (df_to_save[gram_col].notna())
                if mask.any():
                    safe_gram = df_to_save.loc[mask, gram_col].replace(0, pd.NA)
                    computed = (df_to_save.loc[mask, peso_col].astype(float) * 1000.0) / safe_gram.astype(float)
                    df_to_save.loc[mask, metr_col] = computed.fillna(0.0)
            # Arredonda colunas numéricas para 2 casas e mantém tipos numéricos no CSV
            numeric_cols = [metr_col, peso_col, gram_col, 'Tempo(Dec)', 'Taxa Prod.']
            for col in numeric_cols:
                if col in df_to_save.columns:
                    df_to_save[col] = pd.to_numeric(df_to_save[col], errors='coerce').round(2).fillna(0.0)
            # Guarda DataFrame (numérico) e prepara versão para Excel (vírgula decimal)
            self.last_df = df_to_save
            df_for_excel = df_to_save.copy()
            # Colunas que devem ser formatadas com vírgula decimal na exportação
            excel_numeric_cols = [metr_col, peso_col, gram_col, 'Tempo(Dec)', 'Taxa Prod.']
            for col in excel_numeric_cols:
                if col in df_for_excel.columns:
                    # Taxa Prod. com 4 casas decimais, outros com 2
                    if col == 'Taxa Prod.':
                        df_for_excel[col] = df_for_excel[col].apply(lambda v: f"{v:.3f}".replace('.', ',') if pd.notna(v) else '')
                    else:
                        df_for_excel[col] = df_for_excel[col].apply(lambda v: f"{v:.2f}".replace('.', ',') if pd.notna(v) else '')
            # Salva CSV com separador ';' e texto formatado para Excel PT-BR
            df_for_excel.to_csv(path, sep=';', encoding='utf-8-sig', index=False)
            messagebox.showinfo("Sucesso", f"Relatório salvo em:\n{path}")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao salvar o arquivo:\n{e}")


if __name__ == '__main__':
    app = App()
    try:
        app.mainloop()
    except KeyboardInterrupt:
        try:
            app.quit()
        except Exception:
            pass