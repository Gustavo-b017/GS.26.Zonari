import { useState } from 'react';
import { Alert, BottomSheet, Button, Lista, ListItem, Badge, type TomBadge } from '../../design-system';
import { useSessao } from '../../shared/sessao';
import type { Gravidade, Ponto } from '../../shared/tipos';
import { confirmarPonto, ocultarPonto, ROTULO_GRAVIDADE, ROTULO_TIPO } from './api';

export const MSG_OCULTADO = 'Ponto ocultado. Ele some do mapa para todos.';

const TOM: Record<Gravidade, TomBadge> = { baixa: 'baixo', media: 'moderado', alta: 'elevado' };

const plural = (n: number, um: string, varios: string) => `${n} ${n === 1 ? um : varios}`;

/**
 * Pontos de atenção com gravidade em texto e ação "Confirmar" (só de outro morador, uma vez).
 * Operador vê "Ocultar ponto" (confirmação em BottomSheet). A regra real é do backend (403).
 */
export function ListaPontos({
  pontos,
  onMudou,
  onOcultado,
}: {
  pontos: Ponto[];
  onMudou?: () => void;
  /** Chamado antes de onMudou quando um ponto é ocultado (o detalhe pode fechar). */
  onOcultado?: () => void;
}) {
  const { usuario } = useSessao();
  const operador = usuario?.papel === 'operador';
  const [locais, setLocais] = useState<Record<number, Ponto>>({});
  const [ocupado, setOcupado] = useState<number | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const [aOcultar, setAOcultar] = useState<Ponto | null>(null);
  const [ocultando, setOcultando] = useState(false);
  const [erroOcultar, setErroOcultar] = useState<string | null>(null);
  const [sucesso, setSucesso] = useState<string | null>(null);

  async function confirmar(id: number) {
    setOcupado(id);
    setErro(null);
    try {
      const novo = await confirmarPonto(id);
      setLocais((l) => ({ ...l, [id]: novo }));
      onMudou?.();
    } catch (e) {
      setErro(e instanceof Error ? e.message : 'Não foi possível confirmar.');
    } finally {
      setOcupado(null);
    }
  }

  async function ocultar() {
    if (!aOcultar) return;
    setOcultando(true);
    setErroOcultar(null);
    try {
      await ocultarPonto(aOcultar.id);
      setAOcultar(null);
      setSucesso(MSG_OCULTADO);
      onOcultado?.();
      onMudou?.();
    } catch (e) {
      setErroOcultar(e instanceof Error ? e.message : 'Não foi possível ocultar o ponto.');
    } finally {
      setOcultando(false);
    }
  }

  return (
    <>
      {erro && <Alert tom="erro">{erro}</Alert>}
      {sucesso && <Alert tom="info">{sucesso}</Alert>}
      <Lista>
        {pontos.map((original) => {
          const p = locais[original.id] ?? original;
          return (
            <ListItem
              key={p.id}
              titulo={ROTULO_TIPO[p.tipo]}
              apoio={
                <>
                  {p.descricao && <span>{p.descricao}</span>}
                  <span>{plural(p.confirmacoes, 'confirmação', 'confirmações')}</span>
                  <Badge tom={TOM[p.gravidade]}>Gravidade {ROTULO_GRAVIDADE[p.gravidade]}</Badge>
                </>
              }
              acao={
                <>
                  {p.meu ? (
                    <strong role="status">Você relatou</strong>
                  ) : p.ja_confirmei ? (
                    <strong role="status">Você confirmou</strong>
                  ) : (
                    <Button
                      variant="secondary"
                      loading={ocupado === p.id}
                      aria-label={`Confirmar: ${ROTULO_TIPO[p.tipo]}`}
                      onClick={() => confirmar(p.id)}
                    >
                      Confirmar
                    </Button>
                  )}
                  {operador && (
                    <Button
                      variant="danger"
                      aria-label={`Ocultar ponto: ${ROTULO_TIPO[p.tipo]}`}
                      onClick={() => {
                        setErroOcultar(null);
                        setAOcultar(p);
                      }}
                    >
                      Ocultar ponto
                    </Button>
                  )}
                </>
              }
            />
          );
        })}
      </Lista>
      <BottomSheet
        aberto={aOcultar !== null}
        titulo="Ocultar este ponto?"
        onFechar={() => {
          if (!ocultando) setAOcultar(null);
        }}
      >
        <p>O ponto some do mapa para todos. Use para relato falso, ofensivo ou com dado pessoal.</p>
        {erroOcultar && <Alert tom="erro">{erroOcultar}</Alert>}
        <div className="acoes">
          <Button variant="ghost" disabled={ocultando} onClick={() => setAOcultar(null)}>
            Cancelar
          </Button>
          <Button variant="danger" loading={ocultando} onClick={ocultar}>
            Ocultar ponto
          </Button>
        </div>
      </BottomSheet>
    </>
  );
}
