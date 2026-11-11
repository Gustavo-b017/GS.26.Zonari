import { useState } from 'react';
import { ApiError } from '../../shared/api-client';
import type { Casa, Endereco, EnderecoOcr, RespostaOcrCasa } from '../../shared/tipos';
import { casaManual, confirmarCasa, ocrCasa, type OrigemConfirmacao } from './api';

export type CamposEndereco = Record<keyof Endereco, string>;
export type Etapa = 'escolha' | 'enviando' | 'revisao' | 'digitar' | 'pin' | 'sucesso';

const MSG_NAO_LOCALIZADO = 'Não encontramos esse endereço. Marque sua casa no mapa.';

function camposIniciais(): CamposEndereco {
  return { ...camposDe(null), uf: 'SP', cidade: 'São Paulo' };
}

export const CAMPOS_ENDERECO: (keyof Endereco)[] = [
  'logradouro',
  'numero',
  'complemento',
  'bairro',
  'cidade',
  'uf',
  'cep',
];

export function camposDe(e: EnderecoOcr | null | undefined): CamposEndereco {
  return Object.fromEntries(CAMPOS_ENDERECO.map((c) => [c, e?.[c] ?? ''])) as CamposEndereco;
}

function enderecoDe(c: CamposEndereco): Endereco {
  const limpo = Object.fromEntries(CAMPOS_ENDERECO.map((k) => [k, c[k].trim()])) as CamposEndereco;
  const { complemento, ...resto } = limpo;
  return complemento ? { ...resto, complemento } : resto;
}

export type ErrosCampos = Partial<Record<keyof Endereco, string>>;

/** Mensagens de validação da Visão são texto livre; identifica o campo pelo nome ou pela sigla. */
function campoDoErro(msg: string): keyof Endereco | undefined {
  const obrigatorio = /campo obrigatório ausente: (\w+)/.exec(msg)?.[1] as keyof Endereco | undefined;
  if (obrigatorio && CAMPOS_ENDERECO.includes(obrigatorio)) return obrigatorio;
  if (/CEP/.test(msg)) return 'cep';
  if (/UF/.test(msg)) return 'uf';
  if (/número/i.test(msg)) return 'numero';
  return undefined;
}

function errosDeEndereco(erros: string[]): { porCampo: ErrosCampos; gerais: string[] } {
  const porCampo: ErrosCampos = {};
  const gerais: string[] = [];
  for (const msg of erros) {
    const campo = campoDoErro(msg);
    if (campo) porCampo[campo] = [porCampo[campo], msg].filter(Boolean).join(' ');
    else gerais.push(msg);
  }
  return { porCampo, gerais };
}

function msgOcr(err: unknown): string {
  if (err instanceof ApiError) {
    if (err.status === 413) return 'A foto passou de 10 MB. Tire outra ou envie uma imagem menor.';
    if (err.status === 422)
      return 'Não conseguimos ler essa foto. Tente outra, com o comprovante inteiro e bem iluminado.';
    if (err.status === 0) return err.message;
  }
  return 'Não foi possível ler a foto agora. Tente de novo.';
}

export function useCadastroCasa() {
  const [etapa, setEtapa] = useState<Etapa>('escolha');
  const [retornoPin, setRetornoPin] = useState<Etapa>('escolha');
  const [ocupado, setOcupado] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const [ocr, setOcr] = useState<RespostaOcrCasa | null>(null);
  const [original, setOriginal] = useState<CamposEndereco>(camposIniciais);
  const [campos, setCampos] = useState<CamposEndereco>(camposIniciais);
  const [casa, setCasa] = useState<Casa | null>(null);
  const [errosCampo, setErrosCampo] = useState<ErrosCampos>({});
  const [errosGerais, setErrosGerais] = useState<string[]>([]);

  const editado = CAMPOS_ENDERECO.some((k) => campos[k] !== original[k]);

  async function enviarFoto(arquivo: File) {
    setErro(null);
    setEtapa('enviando');
    setOcupado(true);
    try {
      const r = await ocrCasa(arquivo);
      const c = camposDe(r.endereco_titular);
      setOcr(r);
      setOriginal(c);
      setCampos(c);
      setEtapa('revisao');
    } catch (err) {
      setErro(msgOcr(err));
      setEtapa('escolha');
    } finally {
      setOcupado(false);
    }
  }

  async function confirmar() {
    const origem: OrigemConfirmacao = !ocr ? 'digitado' : editado ? 'ocr_corrigido' : 'ocr_confirmado';
    setErro(null);
    setErrosCampo({});
    setErrosGerais([]);
    setOcupado(true);
    try {
      setCasa(await confirmarCasa(enderecoDe(campos), origem));
      setEtapa('sucesso');
    } catch (err) {
      const naoLocalizado = err instanceof ApiError && err.codigo === 'endereco_nao_localizado';
      const invalido = err instanceof ApiError && err.codigo === 'endereco_invalido';
      const { porCampo, gerais } = invalido ? errosDeEndereco(err.erros) : { porCampo: {}, gerais: [] };
      setErro(
        naoLocalizado
          ? MSG_NAO_LOCALIZADO
          : err instanceof ApiError
            ? err.message
            : 'Não foi possível confirmar agora. Tente de novo.',
      );
      setErrosCampo(porCampo);
      setErrosGerais(gerais);
      if (naoLocalizado) {
        setRetornoPin(ocr ? 'revisao' : 'digitar');
        setEtapa('pin');
      }
    } finally {
      setOcupado(false);
    }
  }

  async function salvarPin(lat: number, lng: number) {
    setErro(null);
    setOcupado(true);
    try {
      setCasa(await casaManual(lat, lng));
      setEtapa('sucesso');
    } catch (err) {
      setErro(err instanceof ApiError ? err.message : 'Não foi possível salvar a localização. Tente de novo.');
    } finally {
      setOcupado(false);
    }
  }

  /** Volta do pin para o formulário de onde veio (se houve). */
  function corrigirEndereco() {
    setEtapa(retornoPin);
  }

  function irParaEscolha() {
    setErro(null);
    setErrosCampo({});
    setErrosGerais([]);
    setOcr(null);
    setCasa(null);
    setEtapa('escolha');
  }

  function escolherDigitar() {
    setCampos(camposIniciais());
    setOriginal(camposIniciais());
    setEtapa('digitar');
  }

  function escolherMapa() {
    setRetornoPin('escolha');
    setEtapa('pin');
  }

  function setCampo(campo: keyof Endereco, valor: string) {
    setCampos((atual) => ({ ...atual, [campo]: valor }));
    setErrosCampo((atual) => {
      if (!atual[campo]) return atual;
      const novo = { ...atual };
      delete novo[campo];
      return novo;
    });
  }

  return {
    etapa,
    ocupado,
    erro,
    errosCampo,
    errosGerais,
    ocr,
    campos,
    editado,
    casa,
    setCampo,
    enviarFoto,
    confirmar,
    salvarPin,
    retornoPin,
    corrigirEndereco,
    irParaEscolha,
    escolherDigitar,
    escolherMapa,
  };
}
