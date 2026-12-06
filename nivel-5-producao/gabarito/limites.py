"""Limite de uso por pessoa: custo e número de relatórios por mês.

Solução de referência do módulo 5.6. Executado e testado. Não chama nenhuma API.

O registro fica em um arquivo JSON, por mês e por pessoa. É um controle simples, para uma equipe pequena que usa
a página em um computador da empresa. Ele complementa, e não substitui, o limite de gasto da organização no
Console da Anthropic, que é o teto real.
"""

import json
from datetime import date
from pathlib import Path

LIMITE_MENSAL_USD = 5.00          # por pessoa
LIMITE_MENSAL_RELATORIOS = 20     # por pessoa


class Limites:
    def __init__(self, caminho, limite_usd=LIMITE_MENSAL_USD, limite_relatorios=LIMITE_MENSAL_RELATORIOS, hoje=None):
        self.caminho = Path(caminho)
        self.limite_usd, self.limite_relatorios = limite_usd, limite_relatorios
        self.mes = (hoje or date.today()).strftime("%Y-%m")

    def _ler(self):
        if not self.caminho.exists():
            return {}
        return json.loads(self.caminho.read_text(encoding="utf-8"))

    def uso(self, pessoa):
        """Custo e relatórios da pessoa no mês corrente."""
        return self._ler().get(self.mes, {}).get(pessoa, {"custo_usd": 0.0, "relatorios": 0, "falhas": 0})

    def pode_rodar(self, pessoa):
        """(True, teto da próxima execução) ou (False, mensagem para a pessoa)."""
        uso = self.uso(pessoa)
        restante = round(self.limite_usd - uso["custo_usd"], 4)
        if uso["relatorios"] + uso["falhas"] >= self.limite_relatorios:
            return False, (f"Você já gerou {self.limite_relatorios} rascunhos neste mês, o limite por pessoa. "
                           "Fale com a pessoa responsável pela ferramenta se precisar de mais.")
        if restante <= 0.05:
            limite = f"{self.limite_usd:.2f}".replace(".", ",")
            return False, (f"O seu limite de US$ {limite} por mês foi atingido. "
                           "Fale com a pessoa responsável pela ferramenta se precisar de mais.")
        return True, restante

    def registrar(self, pessoa, custo_usd, concluido):
        dados = self._ler()
        uso = dados.setdefault(self.mes, {}).setdefault(pessoa, {"custo_usd": 0.0, "relatorios": 0, "falhas": 0})
        uso["custo_usd"] = round(uso["custo_usd"] + custo_usd, 4)
        uso["relatorios" if concluido else "falhas"] += 1
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self.caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
        return uso
