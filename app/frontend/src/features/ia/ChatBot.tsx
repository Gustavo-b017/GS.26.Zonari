import { useEffect, useRef, useState, type FormEvent } from 'react';
import { Alert, Balao, BottomSheet, Button, Fab, Field, Spinner, Textarea } from '../../design-system';
import { perguntar } from './api';

const MAX = 500; // igual ao limite do backend (ia/dominio.py)

interface Mensagem {
  minha: boolean;
  texto: string;
  fontes?: string[];
}

/** Id da fonte ("arquivo.md#Seção") vira só o título da seção. */
const tituloFonte = (id: string) => id.split('#')[1] ?? id;

/** Botão flutuante + painel de chat de dúvidas sobre o Zonari. Sem histórico enviado: cada pergunta é independente. */
export function ChatBot() {
  const [aberto, setAberto] = useState(false);
  const [mensagens, setMensagens] = useState<Mensagem[]>([]);
  const [texto, setTexto] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [erro, setErro] = useState<string | null>(null);
  const ctl = useRef<AbortController | null>(null);
  const fim = useRef<HTMLDivElement>(null);

  useEffect(() => () => ctl.current?.abort(), []);
  useEffect(() => {
    fim.current?.scrollIntoView?.({ block: 'end' });
  }, [mensagens, enviando]);

  async function enviar(e: FormEvent) {
    e.preventDefault();
    const pergunta = texto.trim();
    if (!pergunta || enviando) return;
    setMensagens((m) => [...m, { minha: true, texto: pergunta }]);
    setTexto('');
    setErro(null);
    setEnviando(true);
    ctl.current = new AbortController();
    try {
      const r = await perguntar(pergunta, ctl.current.signal);
      setMensagens((m) => [...m, { minha: false, texto: r.resposta, fontes: r.fontes }]);
    } catch (err) {
      if (ctl.current.signal.aborted) return;
      setErro(err instanceof Error ? err.message : 'Não foi possível responder agora. Tente de novo.');
    } finally {
      setEnviando(false);
    }
  }

  return (
    <>
      <Fab className="fab--global" icone="chat" rotulo="Dúvidas" aria-haspopup="dialog" onClick={() => setAberto(true)} />
      <BottomSheet aberto={aberto} titulo="Dúvidas sobre o Zonari" onFechar={() => setAberto(false)}>
        <div className="chat">
          <div className="chat__lista" role="log" aria-live="polite">
            {mensagens.length === 0 && <Balao>Oi! Pergunte como o Zonari funciona: hexágonos, relatos, cadastro da casa, círculo.</Balao>}
            {mensagens.map((m, i) => (
              <Balao
                key={i}
                minha={m.minha}
                rodape={m.fontes && m.fontes.length > 0 ? `Fontes: ${m.fontes.map(tituloFonte).join('; ')}` : undefined}
              >
                {m.texto}
              </Balao>
            ))}
            {enviando && <Spinner rotulo="Pensando na resposta" />}
            <div ref={fim} />
          </div>
          {erro && <Alert tom="erro">{erro}</Alert>}
          <form className="chat__form" onSubmit={enviar}>
            <Field id="chat-pergunta" label="Sua pergunta" ajuda="Respostas geradas por IA; podem conter imprecisões.">
              <Textarea
                rows={2}
                maxLength={MAX}
                value={texto}
                onChange={(e) => setTexto(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key !== 'Enter' || e.shiftKey || e.nativeEvent.isComposing) return;
                  e.preventDefault();
                  e.currentTarget.form?.requestSubmit();
                }}
              />
            </Field>
            <Button type="submit" disabled={enviando || !texto.trim()}>
              {enviando ? 'Enviando…' : 'Enviar'}
            </Button>
          </form>
        </div>
      </BottomSheet>
    </>
  );
}
