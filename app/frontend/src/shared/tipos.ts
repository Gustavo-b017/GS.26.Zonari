// Tipos do contrato (app/CONTRATO.md). Fonte da verdade: o contrato.

export type Papel = 'morador' | 'operador';
export type Nivel = 'baixo' | 'moderado' | 'elevado';
export type TipoPonto = 'luz_apagada' | 'rua_deserta' | 'calcada_ruim' | 'outro';
export type Gravidade = 'baixa' | 'media' | 'alta';

export interface Usuario {
  id: number;
  nome: string;
  email: string;
  papel: Papel;
  tem_casa: boolean;
}

export interface Sessao {
  token: string;
  usuario: Usuario;
}

export interface HexagonoResumo {
  h3: string;
  score: number;
  nivel: Nivel;
  bos_12m: number;
  pontos_ativos: number;
  estimado: boolean;
}

export interface BosPorCategoria {
  furto: number;
  roubo: number;
  contra_pessoa: number;
  outros: number;
}

export interface HexagonoDetalhe {
  h3: string;
  score: number;
  nivel: Nivel;
  bos_12m: number;
  bos_por_categoria: BosPorCategoria;
  bairro: string | null;
  pontos: Ponto[];
  estimado: boolean;
}

export interface Ponto {
  id: number;
  tipo: TipoPonto;
  descricao: string | null;
  lat: number;
  lng: number;
  h3: string;
  confirmacoes: number;
  confirmado: boolean;
  gravidade: Gravidade;
  criado_em: string;
  expira_em: string;
  meu: boolean;
  ja_confirmei: boolean;
  /** Só na resposta do POST: o relato virou confirmação de um ponto existente (200). */
  agrupado?: boolean;
}

export interface NovoPonto {
  tipo: TipoPonto;
  descricao?: string;
  lat: number;
  lng: number;
}

export interface Endereco {
  logradouro: string;
  numero: string;
  complemento?: string;
  bairro: string;
  cidade: string;
  uf: string;
  cep: string;
}

export interface Casa {
  lat: number;
  lng: number;
  h3: string;
  nivel: Nivel;
  score: number;
  origem: string;
}

/** Endereço sugerido pelo OCR: qualquer campo pode vir vazio (null). */
export type EnderecoOcr = { [K in keyof Endereco]?: string | null };

/** Saída de /comprovantes/ocr da Visão (Entregaveis/Visão.Computacional/README.md). */
export interface RespostaOcrCasa {
  empresa: string | null;
  tipo_documento: string | null;
  confianca_empresa: number;
  endereco_titular: EnderecoOcr | null;
  confianca_endereco: number;
  erros_validacao: string[];
  cep_consistente: boolean;
  revisao_reforcada: boolean;
  aviso: string | null;
  imagem_corrigida_base64: string | null;
}

export interface Membro {
  usuario_id: number;
  nome: string;
  nivel_casa: Nivel | null;
  tem_casa: boolean;
}

/** GET /api/me/resumo: contagens do próprio usuário. */
export interface Resumo {
  relatos: number;
  confirmacoes: number;
  membros_circulo: number;
}

export interface Convite {
  codigo: string;
  expira_em: string;
}

/** GET /api/ia/avisos/{h3}. `indisponivel`: não publicável ou modelo fora do ar; `sem_dados`: nada a resumir. */
export interface AvisoIA {
  estado: 'publicado' | 'indisponivel' | 'sem_dados';
  aviso: { resumo: string; nivel: Nivel; categorias: string[]; recomendacoes: string[] } | null;
  gerado_em: string | null;
}

/** POST /api/ia/chat. */
export interface RespostaChat {
  resposta: string;
  fontes: string[];
  confianca: 'alta' | 'media' | 'baixa';
  fora_do_escopo: boolean;
}
