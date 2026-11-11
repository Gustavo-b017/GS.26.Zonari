import { useEffect, useRef } from 'react';
import {
  Alert,
  Badge,
  Button,
  Card,
  ImagemPrevia,
  OpcaoCartao,
  ScreenHeader,
  Spinner,
  Texto,
} from '../../design-system';
import type { Nivel } from '../../shared/tipos';
import { EnderecoForm } from './EnderecoForm';
import { PinManual } from './PinManual';
import { useCadastroCasa, type Etapa } from './useCadastroCasa';

const NIVEL: Record<Nivel, string> = { baixo: 'baixo', moderado: 'moderado', elevado: 'elevado' };

const TITULO: Record<Etapa, string> = {
  escolha: 'Onde fica sua casa?',
  enviando: 'Lendo o comprovante',
  revisao: 'Confirme o endereço',
  digitar: 'Digite o endereço',
  pin: 'Marque sua casa no mapa',
  sucesso: 'Casa cadastrada',
};

interface CadastroCasaScreenProps {
  atualizando?: boolean;
  aoConcluir: () => void;
  aoVoltar?: () => void;
}

export function CadastroCasaScreen({ aoConcluir, aoVoltar }: CadastroCasaScreenProps) {
  const c = useCadastroCasa();
  const revisao = c.ocr?.revisao_reforcada ?? false;
  const titulo = useRef<HTMLHeadingElement>(null);

  useEffect(() => titulo.current?.focus(), [c.etapa]);

  const formulario = (children: React.ReactNode, aoEnviar: () => void) => (
    <form
      className="formulario"
      onSubmit={(e) => {
        e.preventDefault();
        aoEnviar();
      }}
    >
      {c.errosGerais.length > 0 && <Alert tom="erro">{c.errosGerais.join(' ')}</Alert>}
      {children}
      <Button type="submit" block loading={c.ocupado}>
        Confirmar endereço
      </Button>
    </form>
  );

  return (
    <main className={c.etapa === 'pin' ? 'tela tela--cheia' : 'tela'}>
      <ScreenHeader
        titulo={TITULO[c.etapa]}
        apoio={c.etapa === 'escolha' ? 'Só você vê a localização. A foto é lida e descartada.' : undefined}
        tituloRef={titulo}
      />

      {c.erro && <Alert tom="erro">{c.erro}</Alert>}

      {c.etapa === 'escolha' && (
        <>
          <OpcaoCartao
            id="foto-comprovante"
            icone="camera"
            titulo="Foto da conta de luz, água ou internet"
            descricao="Lemos o endereço da foto para você confirmar"
            onEscolherArquivo={c.enviarFoto}
          />
          <OpcaoCartao
            icone="lapis"
            titulo="Digitar o endereço"
            descricao="Rua, número, bairro e CEP"
            onClick={c.escolherDigitar}
          />
          <OpcaoCartao
            icone="pin"
            titulo="Marcar no mapa"
            descricao="Arraste o mapa até a sua casa"
            onClick={c.escolherMapa}
          />
        </>
      )}

      {c.etapa === 'enviando' && (
        <Card>
          <Spinner rotulo="Lendo o comprovante" />
          <p>Lendo o comprovante…</p>
        </Card>
      )}

      {c.etapa === 'revisao' &&
        c.ocr &&
        formulario(
          <>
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
          </>,
          () => void c.confirmar(),
        )}

      {c.etapa === 'digitar' &&
        formulario(
          <Card>
            <EnderecoForm
              idPrefixo="casa"
              valor={c.campos}
              naoIdentificados={false}
              erros={c.errosCampo}
              onMudar={c.setCampo}
            />
          </Card>,
          () => void c.confirmar(),
        )}

      {c.etapa === 'pin' && (
        <>
          <PinManual ocupado={c.ocupado} onMarcar={(lat, lng) => void c.salvarPin(lat, lng)} />
          {c.retornoPin !== 'escolha' && (
            <Button variant="ghost" block onClick={c.corrigirEndereco}>
              Corrigir endereço
            </Button>
          )}
        </>
      )}

      {c.etapa === 'sucesso' && c.casa && (
        <>
          <Card>
            <Badge tom={c.casa.nivel}>Nível de atenção: {NIVEL[c.casa.nivel]}</Badge>
            <Texto icone="cadeado">Só você vê a localização da sua casa.</Texto>
          </Card>
          <Button block onClick={() => (window.location.hash = 'mapa')}>
            Ver no mapa
          </Button>
          <Button variant="secondary" block onClick={aoConcluir}>
            Concluir
          </Button>
        </>
      )}

      {c.etapa === 'escolha' && aoVoltar && (
        <Button variant="ghost" block onClick={aoVoltar}>
          Voltar
        </Button>
      )}
      {c.etapa !== 'escolha' && c.etapa !== 'sucesso' && c.etapa !== 'enviando' && (
        <Button variant="ghost" block onClick={c.irParaEscolha}>
          Voltar
        </Button>
      )}
    </main>
  );
}
