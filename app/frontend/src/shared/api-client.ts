// Cliente HTTP base: token Bearer, erro com detail em PT-BR, 401 limpa a sessão.
// Os endpoints ficam em features/<contexto>/api.ts.

const BASE = '/api';
const CHAVE_TOKEN = 'zonari.token';

type Dados = Record<string, unknown> | null;
export type Metodo = 'GET' | 'POST' | 'PUT' | 'DELETE';

let token: string | null = null;
try {
  token = localStorage.getItem(CHAVE_TOKEN);
} catch {
  // storage bloqueado: sessão fica só em memória
}

export function getToken(): string | null {
  return token;
}

export function setToken(novo: string | null): void {
  token = novo;
  try {
    if (novo) localStorage.setItem(CHAVE_TOKEN, novo);
    else localStorage.removeItem(CHAVE_TOKEN);
  } catch {
    // ignora: vale só para a aba atual
  }
}

let aoSessaoExpirada: (() => void) | null = null;
export function aoExpirarSessao(fn: () => void): void {
  aoSessaoExpirada = fn;
}

export class ApiError extends Error {
  status: number;
  codigo?: string;
  /** Lista de erros do corpo (ex.: 422 endereco_invalido). Vazia se o corpo não trouxe. */
  erros: string[];
  /** Corpo JSON bruto do erro, para quem precisar de campos extras. */
  corpo: Dados;

  constructor(status: number, mensagem: string, codigo?: string, erros: string[] = [], corpo: Dados = null) {
    super(mensagem);
    this.name = 'ApiError';
    this.status = status;
    this.codigo = codigo;
    this.erros = erros;
    this.corpo = corpo;
  }
}

const MENSAGEM_CODIGO: Record<string, string> = {
  endereco_invalido: 'Confira os campos do endereço.',
  endereco_nao_localizado: 'Não encontramos esse endereço. Você pode marcar a casa no mapa.',
};

const MENSAGEM_STATUS: Record<number, string> = {
  401: 'Sua sessão expirou. Entre de novo.',
  403: 'Você não tem permissão para isso.',
  404: 'Não encontramos o que você procurava.',
  409: 'Essa ação já foi feita.',
  413: 'Arquivo grande demais.',
  422: 'Confira os dados informados.',
  429: 'Muitas tentativas. Tente de novo em alguns minutos.',
};

/** Mensagens PT-BR para erros de validação Pydantic (`type` + campo final do `loc`). */
const MENSAGEM_VALIDACAO: Record<string, string> = {
  'string_too_long:descricao': 'A descrição pode ter até 140 caracteres.',
};

function lerCodigo(dados: Dados): string | undefined {
  const det = dados?.detail;
  const cod = (det && typeof det === 'object' && !Array.isArray(det) ? (det as Record<string, unknown>).codigo : undefined) ?? dados?.codigo;
  return typeof cod === 'string' ? cod : undefined;
}

/** `detail` em lista (Pydantic 422: `[{loc, msg, type}]`) vira mensagens legíveis. */
function errosDeValidacao(detail: unknown): string[] {
  if (!Array.isArray(detail)) return [];
  return detail.flatMap((item: unknown) => {
    if (!item || typeof item !== 'object') return [];
    const { loc, msg, type } = item as { loc?: unknown; msg?: unknown; type?: unknown };
    const campo = Array.isArray(loc) ? loc[loc.length - 1] : undefined;
    const traduzida = typeof type === 'string' && typeof campo === 'string' ? MENSAGEM_VALIDACAO[`${type}:${campo}`] : undefined;
    if (traduzida) return [traduzida];
    return typeof msg === 'string' ? [msg] : [];
  });
}

function erroDe(status: number, dados: Dados): ApiError {
  const codigo = lerCodigo(dados);
  const detail = dados?.detail;
  const lista = dados?.erros;
  const erros = [
    ...(Array.isArray(lista) ? lista.filter((e): e is string => typeof e === 'string') : []),
    ...errosDeValidacao(detail),
  ];
  const mensagem =
    typeof detail === 'string'
      ? detail
      : (erros.length > 0 && Array.isArray(detail) && erros[0]) ||
        (codigo && MENSAGEM_CODIGO[codigo]) ||
        MENSAGEM_STATUS[status] ||
        'Algo deu errado. Tente de novo.';
  return new ApiError(status, mensagem, codigo, erros, dados);
}

export async function requisitar<T>(
  metodo: Metodo,
  caminho: string,
  opcoes: { corpo?: unknown; formulario?: FormData; sinal?: AbortSignal } = {},
): Promise<T> {
  const cabecalhos: Record<string, string> = {};
  const tokenEnviado = token;
  if (tokenEnviado) cabecalhos.Authorization = `Bearer ${tokenEnviado}`;

  let corpo: BodyInit | undefined;
  if (opcoes.formulario) {
    corpo = opcoes.formulario; // o navegador define o Content-Type multipart
  } else if (opcoes.corpo !== undefined) {
    cabecalhos['Content-Type'] = 'application/json';
    corpo = JSON.stringify(opcoes.corpo);
  }

  let resp: Response;
  try {
    resp = await fetch(BASE + caminho, { method: metodo, headers: cabecalhos, body: corpo, signal: opcoes.sinal });
  } catch (e) {
    if (opcoes.sinal?.aborted) throw e; // cancelado pelo chamador: não é erro de rede
    throw new ApiError(0, 'Sem conexão com o servidor. Verifique sua internet.');
  }

  if (resp.status === 204) return undefined as T;

  const dados = (await resp.json().catch((e: unknown) => {
    if (opcoes.sinal?.aborted) throw e; // cancelado durante a leitura do corpo
    return null;
  })) as Dados;
  if (!resp.ok) {
    if (resp.status === 401 && tokenEnviado) aoSessaoExpirada?.();
    throw erroDe(resp.status, dados);
  }
  return dados as unknown as T;
}
