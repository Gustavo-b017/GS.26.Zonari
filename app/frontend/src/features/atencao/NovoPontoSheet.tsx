import { useState, type FormEvent } from 'react';
import { Alert, BottomSheet, Button, ChipGroup, Field, Pictograma, Textarea } from '../../design-system';
import type { TipoPonto } from '../../shared/tipos';
import { ApiError } from '../../shared/api-client';
import { criarPonto, ROTULO_TIPO } from './api';

const MAX = 140;
const OPCOES = (Object.keys(ROTULO_TIPO) as TipoPonto[]).map((valor) => ({
  valor,
  rotulo: ROTULO_TIPO[valor],
  icone: <Pictograma nome={valor} />,
}));

interface NovoPontoSheetProps {
  aberto: boolean;
  local: { lat: number; lng: number } | null;
  onMudarLocal: () => void;
  onFechar: () => void;
  onCriado: (mensagem: string) => void;
}

/** Formulário do relato: tipo (obrigatório), descrição (até 140) e o local já escolhido na mira. */
export function NovoPontoSheet({ aberto, local, onMudarLocal, onFechar, onCriado }: NovoPontoSheetProps) {
  const [tipo, setTipo] = useState<TipoPonto | null>(null);
  const [descricao, setDescricao] = useState('');
  const [erroTipo, setErroTipo] = useState<string | null>(null);
  const [erros, setErros] = useState<string[]>([]);
  const [enviando, setEnviando] = useState(false);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    if (!tipo || !local) return setErroTipo('Escolha o que você viu.');
    setErroTipo(null);
    setErros([]);
    setEnviando(true);
    try {
      const texto = descricao.trim();
      const p = await criarPonto({ tipo, lat: local.lat, lng: local.lng, ...(texto && { descricao: texto }) });
      setTipo(null);
      setDescricao('');
      onCriado(
        p.agrupado
          ? 'Já havia um relato igual aqui: contamos o seu como confirmação.'
          : 'Ponto criado. Ele passa a contar no mapa quando outro morador confirmar.',
      );
    } catch (err) {
      if (err instanceof ApiError && err.erros.length > 0) setErros(err.erros);
      else setErros([err instanceof Error ? err.message : 'Não foi possível enviar. Tente de novo.']);
    } finally {
      setEnviando(false);
    }
  }

  return (
    <BottomSheet aberto={aberto} titulo="Relatar um ponto de atenção" onFechar={onFechar}>
      <form className="formulario" onSubmit={enviar} noValidate>
        <ChipGroup legenda="O que você viu?" opcoes={OPCOES} valor={tipo} onChange={setTipo} erro={erroTipo} />
        <Field id="relato-descricao" label="Descrição (opcional)" ajuda={`${descricao.length}/${MAX}. Não inclua dados pessoais.`}>
          <Textarea maxLength={MAX} value={descricao} onChange={(e) => setDescricao(e.target.value)} />
        </Field>
        {erros.length > 0 && (
          <Alert tom="erro">
            {erros.length === 1 ? (
              erros[0]
            ) : (
              <ul>
                {erros.map((m) => (
                  <li key={m}>{m}</li>
                ))}
              </ul>
            )}
          </Alert>
        )}
        <Button variant="ghost" onClick={onMudarLocal}>
          Mudar o local no mapa
        </Button>
        <Button type="submit" block loading={enviando}>
          Enviar relato
        </Button>
      </form>
    </BottomSheet>
  );
}
