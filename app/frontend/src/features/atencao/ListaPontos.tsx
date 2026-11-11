import { useState } from 'react';
import { Alert, Button, Lista, ListItem, Badge, type TomBadge } from '../../design-system';
import type { Gravidade, Ponto } from '../../shared/tipos';
import { confirmarPonto, ROTULO_GRAVIDADE, ROTULO_TIPO } from './api';

const TOM: Record<Gravidade, TomBadge> = { baixa: 'baixo', media: 'moderado', alta: 'elevado' };

const plural = (n: number, um: string, varios: string) => `${n} ${n === 1 ? um : varios}`;

/** Pontos de atenção com gravidade em texto e ação "Confirmar" (só de outro morador, uma vez). */
export function ListaPontos({ pontos, onMudou }: { pontos: Ponto[]; onMudou?: () => void }) {
  const [locais, setLocais] = useState<Record<number, Ponto>>({});
  const [ocupado, setOcupado] = useState<number | null>(null);
  const [erro, setErro] = useState<string | null>(null);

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

  return (
    <>
      {erro && <Alert tom="erro">{erro}</Alert>}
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
                p.meu ? (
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
                )
              }
            />
          );
        })}
      </Lista>
    </>
  );
}
