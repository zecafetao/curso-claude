"""Rastreio das execuções do agente: um arquivo JSONL com um evento por linha.

Solução de referência do módulo 5.4. Executado e testado. Não chama nenhuma API.

Cada execução tem um identificador. Os eventos registram o que aconteceu e quanto custou, sem o conteúdo:
nenhum texto de pedido, de resposta ou de resultado de ferramenta é gravado. Só nomes, tamanhos, tempos,
tokens e situações. Assim o registro pode ser guardado e compartilhado sem expor dados de clientes.

Tipos de evento:
    inicio      tipo do relatório, modelo, esforço
    volta       uma resposta do modelo: tokens, cache, motivo de parada, segundos, ferramentas pedidas
    ferramenta  uma execução de ferramenta: nome, segundos, tamanho do resultado, erro
    fim         situação final, custo, voltas, segundos, arquivos gerados
"""

import json
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


class Rastreio:
    def __init__(self, caminho, **contexto):
        self.caminho = Path(caminho)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self.execucao = uuid.uuid4().hex[:12]
        self.contexto = contexto          # por exemplo: pessoa, caso de avaliação. Nunca dados de contatos
        self.inicio = time.perf_counter()

    def evento(self, tipo, **dados):
        registro = {"momento": datetime.now(timezone.utc).isoformat(timespec="seconds"), "execucao": self.execucao,
                    "tipo": tipo, **self.contexto, **dados}
        with open(self.caminho, "a", encoding="utf-8") as arquivo:
            arquivo.write(json.dumps(registro, ensure_ascii=False, default=str) + "\n")

    @contextmanager
    def ferramenta(self, nome):
        """Mede uma execução de ferramenta. Quem chama preenche info['caracteres'] e info['erro']."""
        info = {"caracteres": None, "erro": None}
        inicio = time.perf_counter()
        try:
            yield info
        except Exception as erro:
            info["erro"] = type(erro).__name__
            raise
        finally:
            self.evento("ferramenta", nome=nome, segundos=round(time.perf_counter() - inicio, 3),
                        caracteres=info["caracteres"], erro=info["erro"])

    def segundos(self):
        return round(time.perf_counter() - self.inicio, 2)


class SessaoRastreada:
    """Envolve uma sessão MCP para medir cada chamada de ferramenta do servidor."""

    def __init__(self, sessao, rastreio):
        self._sessao, self._rastreio = sessao, rastreio

    async def call_tool(self, name, arguments=None, **opcoes):
        with self._rastreio.ferramenta(name) as info:
            resultado = await self._sessao.call_tool(name=name, arguments=arguments, **opcoes)
            info["caracteres"] = sum(len(getattr(parte, "text", "") or "") for parte in resultado.content)
            info["erro"] = "is_error" if resultado.is_error else None
            return resultado

    def __getattr__(self, nome):
        return getattr(self._sessao, nome)


def ler(caminho):
    """Lê um arquivo de rastreio e devolve a lista de eventos."""
    with open(caminho, encoding="utf-8") as arquivo:
        return [json.loads(linha) for linha in arquivo if linha.strip()]
