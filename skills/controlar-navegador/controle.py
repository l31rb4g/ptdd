"""Controlador Playwright headless, com um navegador de fundo persistente.

O Playwright encerra o navegador que ele mesmo lança. Para que cookies, login e
abas sobrevivam entre chamadas do CLI, um processo de fundo (o "daemon") mantém
o Chromium headless vivo e atende os comandos por um socket Unix no diretório
de estado (ver `_dir_estado`). Cada chamada de `navegador.py` conecta nesse
socket, manda um pedido em JSON e imprime a resposta.

O navegador é próprio da skill: perfil dedicado, headless, sem tocar no
navegador pessoal do usuário.
"""

import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent


def _dir_estado() -> Path:
    """Diretório de estado: perfil, socket, pid e log.

    Fica fora da skill de propósito: o perfil guarda cookies e logins, que não
    devem ser versionados nem publicados junto com o código. Segue a convenção
    XDG (`~/.local/state`) e pode ser trocado com `NAVEGADOR_ESTADO`.
    """
    if os.environ.get('NAVEGADOR_ESTADO'):
        return Path(os.environ['NAVEGADOR_ESTADO']).expanduser()
    raiz = os.environ.get('XDG_STATE_HOME')
    base = Path(raiz).expanduser() if raiz else Path.home() / '.local' / 'state'
    return base / 'controlar-navegador'


ESTADO = _dir_estado()
PERFIL_CHROMIUM = ESTADO / 'chromium'
SOCK = ESTADO / 'sock'
PID = ESTADO / 'daemon.pid'
LOG = ESTADO / 'daemon.log'
TELA_PADRAO = ESTADO / 'tela.png'

TEMPO_LIMITE_MS = 30000   # espera padrão do Playwright por navegação/elemento
ESPERA_DAEMON = 25.0      # segundos aguardando o daemon subir

MAX_REFS = 250
MAX_LINHAS = 500
MAX_NOS = 20000

# Varredura do DOM: marca o clicável/editável e devolve a estrutura legível.
# Guarda os elementos num Map em window.__navegador_skill para click/type
# acharem o alvo pelo número, sem tocar no HTML da página.
_JS_SNAPSHOT = """
(() => {
  const INTERATIVO = new Set(['a','button','input','select','textarea','summary','details']);
  const ROLES = new Set(['button','link','tab','menuitem','menuitemcheckbox','menuitemradio',
                         'checkbox','radio','option','switch','combobox','textbox','searchbox']);
  const PULAR = new Set(['script','style','noscript','head','meta','link','title','br','path']);

  let visitados = 0;
  let n = 0;
  const mapa = new Map();
  const linhas = [];

  const visivel = el => {
    if (!el.getClientRects().length) return false;
    const s = getComputedStyle(el);
    return s.visibility !== 'hidden' && s.opacity !== '0';
  };

  const rotulo = el => {
    let t = el.getAttribute('aria-label') || el.getAttribute('title') ||
            el.getAttribute('placeholder') || '';
    if (!t && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT')) {
      t = el.value || '';
    }
    if (!t) t = el.innerText || el.textContent || '';
    return t.replace(/\\s+/g, ' ').trim().slice(0, 120);
  };

  const walk = (el, nivel) => {
    if (visitados++ > %(max_nos)d || linhas.length > %(max_linhas)d || nivel > 30) return;
    if (PULAR.has(el.tagName.toLowerCase())) return;
    if (!visivel(el)) return;

    const tag = el.tagName.toLowerCase();
    const role = (el.getAttribute('role') || '').toLowerCase();
    const editavel = el.isContentEditable;
    const tab = el.getAttribute('tabindex');

    let clicavel = INTERATIVO.has(tag) || ROLES.has(role) || editavel ||
                   el.hasAttribute('onclick') || (tab !== null && tab !== '-1');
    if (!clicavel) clicavel = getComputedStyle(el).cursor === 'pointer';

    if (clicavel) {
      if (n < %(max_refs)d) {
        n++;
        mapa.set(n, el);
        const edita = editavel || tag === 'input' || tag === 'textarea' || tag === 'select';
        linhas.push({ref: n, papel: role || tag, edita: !!edita,
                     texto: rotulo(el), nivel: nivel});
      }
      return;
    }

    const proprio = Array.from(el.childNodes)
      .filter(c => c.nodeType === 3).map(c => c.textContent).join(' ')
      .replace(/\\s+/g, ' ').trim();
    if (proprio) linhas.push({texto: proprio.slice(0, 200), nivel: nivel});

    for (const c of el.children) walk(c, nivel + 1);
  };

  walk(document.body, 0);
  window.__navegador_skill = { elements: mapa };
  return JSON.stringify(linhas);
})()
""" % {'max_refs': MAX_REFS, 'max_linhas': MAX_LINHAS, 'max_nos': MAX_NOS}

# Rola até o alvo e devolve o centro em coordenadas de viewport (para o mouse).
_JS_CLICK = """
(() => {
  const el = window.__navegador_skill && window.__navegador_skill.elements && window.__navegador_skill.elements.get(%(ref)d);
  if (!el) return JSON.stringify({erro: 'ref %(ref)d nao existe mais'});
  el.scrollIntoView({block: 'center', inline: 'center'});
  const r = el.getBoundingClientRect();
  if (r.width < 1 || r.height < 1) return JSON.stringify({erro: 'elemento sem area visivel'});
  return JSON.stringify({x: r.left + r.width / 2, y: r.top + r.height / 2});
})()
"""

# Rola até o alvo e devolve um rótulo legível para o usuário.
_JS_ALVO = """
(() => {
  const el = window.__navegador_skill && window.__navegador_skill.elements && window.__navegador_skill.elements.get(%(ref)d);
  if (!el) return JSON.stringify({erro: 'ref %(ref)d nao existe mais'});
  el.scrollIntoView({block: 'center', inline: 'center'});
  const r = el.getBoundingClientRect();
  if (r.width < 1 || r.height < 1) return JSON.stringify({erro: 'elemento sem area visivel'});
  let t = el.getAttribute('aria-label') || el.getAttribute('title') || '';
  if (!t && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT')) {
    t = el.value || el.getAttribute('placeholder') || '';
  }
  if (!t) t = el.innerText || el.textContent || '';
  t = t.replace(/\\s+/g, ' ').trim().slice(0, 60);
  const papel = el.getAttribute('role') || el.tagName.toLowerCase();
  return JSON.stringify({rotulo: papel + ' "' + t + '"'});
})()
"""

# Foca o alvo e seleciona o conteúdo, para o texto novo substituir o antigo.
_JS_FOCUS = """
(() => {
  const el = window.__navegador_skill && window.__navegador_skill.elements && window.__navegador_skill.elements.get(%(ref)d);
  if (!el) return 'ref %(ref)d nao existe mais';
  el.scrollIntoView({block: 'center', inline: 'center'});
  el.focus();
  if (el.select) el.select();
  if (el.isContentEditable) document.execCommand('selectAll', false, null);
  return '';
})()
"""

# Muitos sites bloqueiam o UA padrão do Chromium headless, que se identifica
# como "HeadlessChrome". Um UA de Chrome desktop comum evita esse bloqueio.
# A versão vem do Chromium instalado pelo Playwright, para o UA não anunciar
# uma versão inventada. O UA e o locale podem ser trocados por ambiente (ver
# SKILL.md).
_PLATAFORMA_UA = {
    'linux': 'X11; Linux x86_64',
    'darwin': 'Macintosh; Intel Mac OS X 10_15_7',
}
LOCALE = os.environ.get('NAVEGADOR_LOCALE', 'en-US')


def _versao_chromium(pw):
    """Versão do Chromium do Playwright (ex.: '153.0.8010.12'), ou None."""
    try:
        saida = subprocess.run(
            [pw.chromium.executable_path, '--version'],
            capture_output=True, text=True, timeout=15,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r'(\d+\.\d+\.\d+\.\d+)', saida)
    return m.group(1) if m else None


def _agente(pw):
    """User-Agent de Chrome desktop, ou None para usar o padrão do Playwright."""
    if os.environ.get('NAVEGADOR_UA'):
        return os.environ['NAVEGADOR_UA']
    plataforma = _PLATAFORMA_UA.get(sys.platform)
    versao = _versao_chromium(pw)
    if not plataforma or not versao:
        return None
    return (f'Mozilla/5.0 ({plataforma}) AppleWebKit/537.36 '
            f'(KHTML, like Gecko) Chrome/{versao} Safari/537.36')

_ESQUEMA = re.compile(r'^[a-z][a-z0-9+.\-]*:', re.IGNORECASE)


def _normalizar_url(url: str) -> str:
    """Acrescenta https:// quando a URL vem sem esquema (mas preserva data:, file:, etc.)."""
    url = url.strip()
    return url if _ESQUEMA.match(url) else 'https://' + url


class ControleError(Exception):
    pass


def _serializar(valor) -> str:
    if valor is None:
        return ''
    if isinstance(valor, str):
        return valor
    return json.dumps(valor, ensure_ascii=False)


# ----------------------------------------------------------------------
# Operações, executadas dentro do daemon (têm o navegador em mãos)
# ----------------------------------------------------------------------

class Operacoes:
    def __init__(self):
        self._pw = sync_playwright().start()
        PERFIL_CHROMIUM.mkdir(parents=True, exist_ok=True)
        self.contexto = self._pw.chromium.launch_persistent_context(
            user_data_dir=str(PERFIL_CHROMIUM),
            headless=True,
            user_agent=_agente(self._pw),
            locale=LOCALE,
            args=['--no-first-run', '--no-default-browser-check'],
        )
        self.contexto.set_default_timeout(TEMPO_LIMITE_MS)
        self.pagina = None

        # Numa sessão nova o Chromium abre uma aba em branco; fecha para não
        # poluir a listagem de abas.
        paginas = self.contexto.pages
        if len(paginas) == 1 and paginas[0].url in ('about:blank', ''):
            paginas[0].close()

    # -- seleção de aba -------------------------------------------------

    def _paginas(self):
        return [p for p in self.contexto.pages if not p.is_closed()]

    def usar_aba(self, termo=None):
        paginas = self._paginas()
        if not paginas:
            self.pagina = self.contexto.new_page()
            return self.pagina

        if termo:
            t = termo.lower()
            alvo = next((p for p in paginas
                         if t in (p.url or '').lower() or t in self._titulo(p).lower()), None)
            if alvo is None:
                disponiveis = ', '.join(f'"{self._titulo(p)}"' for p in paginas)
                raise ControleError(f'nenhuma aba corresponde a "{termo}". Abertas: {disponiveis}')
        else:
            alvo = self.pagina if self.pagina in paginas else paginas[0]

        self.pagina = alvo
        return alvo

    @staticmethod
    def _titulo(pagina) -> str:
        try:
            return pagina.title() or ''
        except Exception:
            return ''

    def _rotulo_aba(self, pagina) -> str:
        return self._titulo(pagina) or pagina.url or 'aba'

    # -- comandos -------------------------------------------------------

    def tabs(self, **_):
        paginas = self._paginas()
        if not paginas:
            return 'Nenhuma aba aberta.'
        return '\n'.join(f'- {self._titulo(p)}\n  {p.url}' for p in paginas)

    def snapshot(self, aba=None, **_):
        pagina = self.usar_aba(aba)
        bruto = pagina.evaluate(_JS_SNAPSHOT)
        try:
            itens = json.loads(bruto)
        except (TypeError, ValueError):
            raise ControleError('não consegui interpretar a página')
        if not itens:
            return '(página vazia ou ainda carregando)'

        linhas = []
        for item in itens:
            recuo = '  ' * min(item.get('nivel', 0), 25)
            if 'ref' in item:
                edita = ' (editável)' if item.get('edita') else ''
                linhas.append(f'{recuo}[{item["ref"]}] {item["papel"]}{edita} "{item["texto"]}"')
            else:
                linhas.append(f'{recuo}{item["texto"]}')
        texto = '\n'.join(linhas)
        if len(itens) >= MAX_LINHAS:
            texto += '\n... (truncado)'
        return f'# {self._rotulo_aba(pagina)}\n\n{texto}'

    def _alvo(self, pagina, ref) -> str:
        dados = json.loads(pagina.evaluate(_JS_ALVO % {'ref': int(ref)}))
        if 'erro' in dados:
            raise ControleError(f'{dados["erro"]} — rode snapshot de novo')
        return dados.get('rotulo') or f'[{ref}]'

    def clicar(self, ref, aba=None, **_):
        pagina = self.usar_aba(aba)
        rotulo = self._alvo(pagina, ref)
        dados = json.loads(pagina.evaluate(_JS_CLICK % {'ref': int(ref)}))
        if 'erro' in dados:
            raise ControleError(f'{dados["erro"]} — rode snapshot de novo')
        pagina.mouse.click(dados['x'], dados['y'])
        return f'clique em [{ref}] ({rotulo}) em "{self._rotulo_aba(pagina)}"'

    def digitar(self, ref, texto, aba=None, **_):
        pagina = self.usar_aba(aba)
        rotulo = self._alvo(pagina, ref)
        erro = pagina.evaluate(_JS_FOCUS % {'ref': int(ref)})
        if erro:
            raise ControleError(f'{erro} — rode snapshot de novo')
        pagina.keyboard.insert_text(texto)
        return f'digitado em [{ref}] ({rotulo}) em "{self._rotulo_aba(pagina)}"'

    def abrir(self, url, **_):
        pagina = self.contexto.new_page()
        pagina.goto(_normalizar_url(url), wait_until='domcontentloaded')
        self.pagina = pagina
        return f'Aba aberta: {self._rotulo_aba(pagina)} ({pagina.url})'

    def nav(self, url, aba=None, **_):
        pagina = self.usar_aba(aba)
        destino = _normalizar_url(url)
        pagina.goto(destino, wait_until='domcontentloaded')
        return f'navegando para {destino}'

    def js(self, expressao, aba=None, **_):
        pagina = self.usar_aba(aba)
        return _serializar(pagina.evaluate(expressao))

    def screenshot(self, caminho=None, aba=None, **_):
        pagina = self.usar_aba(aba)
        destino = Path(caminho).expanduser() if caminho else TELA_PADRAO
        if not destino.is_absolute():
            destino = Path.cwd() / destino
        destino.parent.mkdir(parents=True, exist_ok=True)
        pagina.screenshot(path=str(destino))
        return f'screenshot salvo em {destino}'

    def executar(self, req: dict) -> dict:
        cmd = req.get('cmd')
        acoes = {
            'tabs': self.tabs,
            'snapshot': self.snapshot,
            'click': self.clicar,
            'type': self.digitar,
            'abrir': self.abrir,
            'nav': self.nav,
            'js': self.js,
            'screenshot': self.screenshot,
        }
        try:
            if cmd == 'stop':
                return {'ok': True, 'out': 'parado', 'parar': True}
            fn = acoes.get(cmd)
            if fn is None:
                raise ControleError(f'comando desconhecido: {cmd}')
            return {'ok': True, 'out': fn(**{k: v for k, v in req.items() if k != 'cmd'})}
        except ControleError as ex:
            return {'ok': False, 'erro': str(ex)}
        except Exception as ex:
            return {'ok': False, 'erro': f'{type(ex).__name__}: {ex}'}

    def encerrar(self):
        try:
            self.contexto.close()
        except Exception:
            pass
        try:
            self._pw.stop()
        except Exception:
            pass


# ----------------------------------------------------------------------
# Daemon
# ----------------------------------------------------------------------

def _socket_ativo(caminho: Path) -> bool:
    """True se há um processo escutando no socket Unix dado."""
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        s.settimeout(1.0)
        s.connect(str(caminho))
        return True
    except OSError:
        return False
    finally:
        s.close()


def _limpar():
    for caminho in (SOCK, PID):
        try:
            caminho.unlink()
        except FileNotFoundError:
            pass


def _migrar_estado_antigo():
    """Versões antigas guardavam o perfil em `<skill>/perfil/`.

    Na primeira execução com o diretório de estado novo, move o perfil antigo
    para lá para não perder cookies e logins. Se o daemon antigo ainda estiver
    no ar, nada é tocado.
    """
    antigo = BASE / 'perfil'
    if not antigo.is_dir() or ESTADO.exists():
        return
    sock_antigo = antigo / 'sock'
    if sock_antigo.exists() and _socket_ativo(sock_antigo):
        return
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(antigo), str(ESTADO))
    except OSError:
        pass


def rodar_daemon():
    """Loop do processo de fundo: serve um pedido por conexão."""
    _migrar_estado_antigo()
    ESTADO.mkdir(parents=True, exist_ok=True)
    _limpar()

    ops = Operacoes()
    PID.write_text(str(os.getpid()))

    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(str(SOCK))
    srv.listen(4)

    def _sair(*_):
        srv.close()
        _limpar()

    signal.signal(signal.SIGTERM, _sair)
    signal.signal(signal.SIGINT, _sair)

    try:
        while True:
            conn, _ = srv.accept()
            with conn:
                arquivo = conn.makefile('rwb')
                linha = arquivo.readline()
                if not linha:
                    continue
                try:
                    req = json.loads(linha)
                except ValueError:
                    resp = {'ok': False, 'erro': 'pedido inválido'}
                else:
                    resp = ops.executar(req)
                arquivo.write((json.dumps(resp, ensure_ascii=False) + '\n').encode())
                arquivo.flush()
                if resp.get('parar'):
                    break
    finally:
        ops.encerrar()
        try:
            srv.close()
        except Exception:
            pass
        _limpar()


# ----------------------------------------------------------------------
# Cliente (usado pelo CLI)
# ----------------------------------------------------------------------

def _conectar():
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(TEMPO_LIMITE_MS / 1000 + 10)
    s.connect(str(SOCK))
    return s


def daemon_vivo() -> bool:
    return SOCK.exists() and _socket_ativo(SOCK)


def pid_daemon():
    try:
        return int(PID.read_text().strip())
    except (FileNotFoundError, ValueError):
        return None


def garantir_daemon():
    """Sobe o daemon (se preciso) e espera o socket ficar disponível."""
    if daemon_vivo():
        return
    # Antes de criar ESTADO: se um perfil antigo existir, ele vira ESTADO.
    _migrar_estado_antigo()
    if SOCK.exists():
        try:
            SOCK.unlink()
        except FileNotFoundError:
            pass
    ESTADO.mkdir(parents=True, exist_ok=True)
    log = open(LOG, 'ab')
    subprocess.Popen(
        [sys.executable, str(BASE / 'navegador.py'), '_daemon'],
        stdin=subprocess.DEVNULL, stdout=log, stderr=log,
        start_new_session=True, cwd=str(BASE),
    )
    prazo = time.monotonic() + ESPERA_DAEMON
    while time.monotonic() < prazo:
        if daemon_vivo():
            return
        time.sleep(0.2)
    raise ControleError(
        f'o navegador headless não subiu. Veja o log em {LOG} para detalhes.'
    )


def _enviar_bruto(req: dict) -> dict:
    try:
        s = _conectar()
    except OSError as ex:
        raise ControleError(f'não consegui falar com o navegador: {ex}')
    with s:
        s.sendall((json.dumps(req, ensure_ascii=False) + '\n').encode())
        arquivo = s.makefile('rb')
        linha = arquivo.readline()
    if not linha:
        raise ControleError('o navegador não respondeu')
    return json.loads(linha)


def enviar(req: dict) -> dict:
    garantir_daemon()
    return _enviar_bruto(req)


def parar_daemon() -> str:
    if not daemon_vivo():
        _limpar()
        return 'já estava parado'
    try:
        _enviar_bruto({'cmd': 'stop'})
    except ControleError:
        pass
    prazo = time.monotonic() + 10
    while time.monotonic() < prazo and daemon_vivo():
        time.sleep(0.2)
    return 'parado'
