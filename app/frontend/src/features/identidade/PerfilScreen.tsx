import { useEffect, useState } from 'react';
import { Alert, Badge, Button, Card, ScreenHeader, Spinner } from '../../design-system';
import { useSessao } from '../../shared/sessao';
import type { Casa, Nivel, Papel } from '../../shared/tipos';
import { obterCasa } from '../moradia/api';

const PAPEL: Record<Papel, string> = { morador: 'Morador', operador: 'Operador' };
const NIVEL: Record<Nivel, string> = { baixo: 'baixo', moderado: 'moderado', elevado: 'elevado' };

type EstadoCasa = { status: 'carregando' } | { status: 'erro' } | { status: 'ok'; casa: Casa | null };

export function PerfilScreen() {
  const { usuario, sair } = useSessao();
  const [casa, setCasa] = useState<EstadoCasa>({ status: 'carregando' });

  useEffect(() => {
    let ativo = true;
    obterCasa()
      .then((c) => ativo && setCasa({ status: 'ok', casa: c }))
      .catch(() => ativo && setCasa({ status: 'erro' }));
    return () => {
      ativo = false;
    };
  }, []);

  if (!usuario) return null;

  return (
    <main className="tela">
      <ScreenHeader titulo="Perfil" />
      <Card>
        <dl className="dados">
          <dt>Nome</dt>
          <dd>{usuario.nome}</dd>
          <dt>E-mail</dt>
          <dd>{usuario.email}</dd>
          <dt>Papel</dt>
          <dd>{PAPEL[usuario.papel]}</dd>
        </dl>
      </Card>
      <Card>
        <h2>Sua casa</h2>
        {casa.status === 'carregando' && <Spinner rotulo="Verificando sua casa" />}
        {casa.status === 'erro' && <Alert tom="atencao">Não foi possível verificar agora. Tente de novo mais tarde.</Alert>}
        {casa.status === 'ok' && casa.casa === null && <p>Você ainda não cadastrou sua casa.</p>}
        {casa.status === 'ok' && casa.casa !== null && (
          <>
            <Badge tom={casa.casa.nivel}>Nível de atenção: {NIVEL[casa.casa.nivel]}</Badge>
            <p>Só você vê a localização da sua casa.</p>
          </>
        )}
        <Button
          variant="secondary"
          block
          onClick={() => {
            window.location.hash = 'casa';
          }}
        >
          {casa.status === 'ok' && casa.casa !== null ? 'Atualizar minha casa' : 'Cadastrar minha casa'}
        </Button>
      </Card>
      <Button variant="secondary" block onClick={sair}>
        Sair
      </Button>
    </main>
  );
}
