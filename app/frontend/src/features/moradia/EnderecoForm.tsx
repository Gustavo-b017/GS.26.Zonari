import { Field, Input } from '../../design-system';
import { CAMPOS_ENDERECO, type CamposEndereco, type ErrosCampos } from './useCadastroCasa';
import type { Endereco } from '../../shared/tipos';

const ROTULOS: Record<keyof Endereco, string> = {
  logradouro: 'Rua ou avenida',
  numero: 'Número',
  complemento: 'Complemento',
  bairro: 'Bairro',
  cidade: 'Cidade',
  uf: 'UF',
  cep: 'CEP',
};

interface EnderecoFormProps {
  idPrefixo: string;
  valor: CamposEndereco;
  naoIdentificados: boolean;
  erros?: ErrosCampos;
  onMudar: (campo: keyof Endereco, valor: string) => void;
}

/** Campos do endereço. Sem "opcional" no complemento, os demais são obrigatórios (validação nativa). */
export function EnderecoForm({ idPrefixo, valor, naoIdentificados, erros = {}, onMudar }: EnderecoFormProps) {
  return (
    <>
      {CAMPOS_ENDERECO.map((campo) => {
        const opcional = campo === 'complemento';
        const vazio = valor[campo].trim() === '';
        const ajuda = opcional ? 'Opcional' : naoIdentificados && vazio ? 'Não identificado na foto' : undefined;
        const id = `${idPrefixo}-${campo}`;
        return (
          <Field key={campo} id={id} label={ROTULOS[campo]} ajuda={ajuda} erro={erros[campo] ?? null}>
            <Input
              value={valor[campo]}
              required={!opcional}
              maxLength={campo === 'uf' ? 2 : undefined}
              autoComplete="off"
              onChange={(e) => onMudar(campo, e.target.value)}
            />
          </Field>
        );
      })}
    </>
  );
}
