import { Alert, Badge, Button, Card, ImagemPrevia, ScreenHeader, Spinner, UploadFoto } from '../../design-system';
import type { Nivel } from '../../shared/tipos';
import { EnderecoForm } from './EnderecoForm';
import { PinManual } from './PinManual';
import { useCadastroCasa } from './useCadastroCasa';

const NIVEL: Record<Nivel, string> = { baixo: 'baixo', moderado: 'moderado', elevado: 'elevado' };

interface CadastroCasaScreenProps {
  atualizando?: boolean;
  aoConcluir: () => void;
  aoVoltar?: () => void;
}

export function CadastroCasaScreen({ atualizando = false, aoConcluir, aoVoltar }: CadastroCasaScreenProps) {
  const c = useCadastroCasa();
  const revisao = c.ocr?.revisao_reforcada ?? false;

  return (
    <main className="tela">
      <ScreenHeader
        titulo={atualizando ? 'Atualizar casa' : 'Cadastrar minha casa'}
        apoio="Use um comprovante de energia, água ou telefone (Enel, Sabesp ou Claro)."
      />

      {c.erro && <Alert tom="erro">{c.erro}</Alert>}

      {c.etapa === 'foto' && (
        <Card>
          <p>A foto é lida e descartada. Guardamos só a localização da casa, visível só para você.</p>
          <UploadFoto id="foto-comprovante" rotulo="Escolher ou tirar foto" onEscolher={c.enviarFoto} />
        </Card>
      )}

      {c.etapa === 'enviando' && (
        <Card>
          <Spinner rotulo="Lendo o comprovante" />
          <p>Lendo o comprovante…</p>
        </Card>
      )}

      {c.etapa === 'revisao' && c.ocr && (
        <form
          className="formulario"
          onSubmit={(e) => {
            e.preventDefault();
            void c.confirmar();
          }}
        >
          {c.errosGerais.length > 0 && <Alert tom="erro">{c.errosGerais.join(' ')}</Alert>}
          <Card>
            <p>
              Empresa identificada: <strong>{c.ocr.empresa ?? 'não identificada'}</strong>
            </p>
            {c.ocr.aviso && <Alert tom={revisao ? 'atencao' : 'info'}>{c.ocr.aviso}</Alert>}
            {revisao && !c.ocr.aviso && (
              <Alert tom="atencao">Confira o endereço com atenção antes de confirmar.</Alert>
            )}
            {c.ocr.imagem_corrigida_base64 && (
              <ImagemPrevia
                src={`data:image/jpeg;base64,${c.ocr.imagem_corrigida_base64}`}
                descricao="Prévia do comprovante lido"
              />
            )}
          </Card>
          <Card>
            <EnderecoForm
              idPrefixo="casa"
              valor={c.campos}
              naoIdentificados={revisao}
              erros={c.errosCampo}
              onMudar={c.setCampo}
            />
          </Card>
          <Button type="submit" block loading={c.ocupado}>
            Confirmar endereço
          </Button>
          <Button variant="ghost" block onClick={c.recomecar}>
            Tentar outra foto
          </Button>
        </form>
      )}

      {c.etapa === 'pin' && (
        <Card>
          <PinManual ocupado={c.ocupado} onMarcar={(lat, lng) => void c.salvarPin(lat, lng)} />
          <Button variant="ghost" block onClick={c.voltar}>
            Corrigir endereço
          </Button>
        </Card>
      )}

      {c.etapa === 'sucesso' && c.casa && (
        <>
          <Card>
            <h2 tabIndex={-1} autoFocus>
              Casa cadastrada
            </h2>
            <Badge tom={c.casa.nivel}>Nível de atenção: {NIVEL[c.casa.nivel]}</Badge>
            <p>Só você vê a localização da sua casa.</p>
          </Card>
          <Button block onClick={aoConcluir}>
            Concluir
          </Button>
        </>
      )}

      {aoVoltar && c.etapa !== 'sucesso' && (
        <Button variant="ghost" block onClick={aoVoltar}>
          Voltar
        </Button>
      )}
    </main>
  );
}
