#!/usr/bin/env python3
"""Controla um navegador Chromium headless via Playwright.

O navegador é próprio da skill (perfil dedicado, fora do diretório da skill),
headless e persistente entre chamadas: ele sobe sozinho na primeira vez e
continua vivo em segundo plano. Nada do navegador pessoal do usuário é tocado.

Exemplos:
    navegador.py tabs
    navegador.py snapshot --aba exemplo
    navegador.py click 8 --aba exemplo
    navegador.py type 5 "admin" --aba exemplo
    navegador.py abrir https://exemplo.com
    navegador.py js "document.title" --aba exemplo
    navegador.py stop
"""

import argparse
import os
import sys
from pathlib import Path

try:
    from controle import (
        ControleError, daemon_vivo, enviar, parar_daemon, pid_daemon,
        rodar_daemon,
    )
except ModuleNotFoundError as ex:
    if ex.name != 'playwright':
        raise
    setup = Path(__file__).resolve().parent / 'setup.sh'
    print(
        'ERRO: falta a dependência "playwright". '
        f'Rode uma vez: bash {setup}',
        file=sys.stderr,
    )
    sys.exit(1)


def _executar(requisicao: dict) -> int:
    resposta = enviar(requisicao)
    if resposta.get('ok'):
        if resposta.get('out'):
            print(resposta['out'])
        return 0
    print(f'ERRO: {resposta.get("erro")}', file=sys.stderr)
    return 1


def main() -> int:
    p = argparse.ArgumentParser(
        description='Controla um Chromium headless (Playwright) próprio da skill.')
    sub = p.add_subparsers(dest='cmd', required=True)

    sub.add_parser('tabs', help='lista as abas abertas')

    s = sub.add_parser('snapshot', help='conteúdo da página, com uma ref [n] por elemento acionável')
    s.add_argument('--aba', help='trecho da URL ou do título da aba alvo')

    s = sub.add_parser('click', help='clica no elemento da ref')
    s.add_argument('ref', type=int)
    s.add_argument('--aba')

    s = sub.add_parser('type', help='digita texto no elemento da ref')
    s.add_argument('ref', type=int)
    s.add_argument('texto')
    s.add_argument('--aba')

    s = sub.add_parser('abrir', help='abre uma URL numa aba nova')
    s.add_argument('url')

    s = sub.add_parser('nav', help='navega na aba atual')
    s.add_argument('url')
    s.add_argument('--aba')

    s = sub.add_parser('js', help='executa JavaScript na página e imprime o valor')
    s.add_argument('expressao')
    s.add_argument('--aba')

    s = sub.add_parser('screenshot', help='salva um PNG da página (útil no modo headless)')
    s.add_argument('caminho', nargs='?', help='arquivo de destino (padrão: diretório de estado)')
    s.add_argument('--aba')

    sub.add_parser('start', help='sobe o navegador headless em segundo plano')
    sub.add_parser('stop', help='encerra o navegador headless')
    sub.add_parser('status', help='diz se o navegador headless está no ar')
    sub.add_parser('_daemon', help=argparse.SUPPRESS)

    args = p.parse_args()

    # Alvo interno: é o processo de fundo; não fala com o socket, o serve.
    if args.cmd == '_daemon':
        rodar_daemon()
        return 0

    try:
        if args.cmd == 'start':
            ja = daemon_vivo()
            enviar({'cmd': 'tabs'})  # sobe (se preciso) e confirma que responde
            print('navegador já estava no ar' if ja else 'navegador headless iniciado')
            return 0

        if args.cmd == 'stop':
            print(parar_daemon())
            return 0

        if args.cmd == 'status':
            if daemon_vivo():
                pid = pid_daemon()
                print(f'rodando (pid {pid})' if pid else 'rodando')
            else:
                print('parado')
            return 0

        # O daemon roda no diretório da skill; resolve o caminho do screenshot
        # aqui para que um valor relativo valha a partir do cwd de quem chamou.
        if args.cmd == 'screenshot' and args.caminho:
            args.caminho = os.path.abspath(os.path.expanduser(args.caminho))

        requisicao = {'cmd': args.cmd}
        for campo in ('aba', 'ref', 'texto', 'url', 'expressao', 'caminho'):
            if hasattr(args, campo):
                requisicao[campo] = getattr(args, campo)
        return _executar(requisicao)

    except ControleError as ex:
        print(f'ERRO: {ex}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
